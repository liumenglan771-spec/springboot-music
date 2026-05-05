package com.jlwl.springbooton398v4.modules.common.controller;

import com.jlwl.springbooton398v4.common.auth.IgnoreAuth;
import com.jlwl.springbooton398v4.common.legacy.R;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.FileSystemResource;
import org.springframework.http.ContentDisposition;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Locale;
import java.util.Set;
import java.util.UUID;

@RestController
@RequestMapping("/file")
public class FileController {

    private static final int FLAC_PICTURE_BLOCK_TYPE = 6;
    private static final int FRONT_COVER_TYPE = 3;
    private static final int MAX_COVER_BYTES = 20 * 1024 * 1024;

    private static final Set<String> ALLOWED_EXTENSIONS = Set.of(
            "jpg", "jpeg", "png", "gif", "webp", "bmp",
            "mp3", "wav", "ogg", "flac", "aac",
            "mp4", "webm",
            "txt", "lrc", "larc", "pdf", "doc", "docx", "xls", "xlsx"
    );

    @Value("${app.upload-dir:E:/javaCode/springbooton398/upload}")
    private String uploadDir;

    @PostMapping("/upload")
    public R upload(@RequestParam("file") MultipartFile file) throws IOException {
        if (file.isEmpty()) {
            return R.error("上传文件不能为空");
        }

        String originalFilename = file.getOriginalFilename();
        String extension = normalizeExtension(StringUtils.getFilenameExtension(originalFilename));
        if (!ALLOWED_EXTENSIONS.contains(extension)) {
            return R.error(400, "不支持的文件类型");
        }

        String fileName = System.currentTimeMillis() + "-" + UUID.randomUUID() + "." + extension;
        Path uploadPath = uploadRoot();
        Files.createDirectories(uploadPath);

        Path dest = uploadPath.resolve(fileName).normalize();
        if (!dest.startsWith(uploadPath)) {
            return R.error(400, "非法文件名");
        }
        file.transferTo(dest);

        R result = R.ok().putValue("file", fileName);
        if ("flac".equals(extension)) {
            try {
                EmbeddedCover cover = extractFlacCover(dest);
                if (cover != null) {
                    String coverFileName = System.currentTimeMillis() + "-" + UUID.randomUUID() + "." + cover.extension();
                    Path coverDest = uploadPath.resolve(coverFileName).normalize();
                    if (coverDest.startsWith(uploadPath)) {
                        Files.write(coverDest, cover.bytes());
                        result.putValue("cover", coverFileName);
                    }
                }
            } catch (IOException | RuntimeException ignored) {
                // Keep the audio upload successful even if embedded artwork is malformed.
            }
        }
        return result;
    }

    @IgnoreAuth
    @RequestMapping("/download")
    public ResponseEntity<FileSystemResource> download(@RequestParam String fileName) {
        String safeName = Path.of(fileName).getFileName().toString();
        Path file = uploadRoot().resolve(safeName).normalize();
        if (!file.startsWith(uploadRoot()) || !Files.isRegularFile(file)) {
            return ResponseEntity.notFound().build();
        }
        FileSystemResource resource = new FileSystemResource(file);
        return ResponseEntity.ok()
                .header(HttpHeaders.CONTENT_DISPOSITION, ContentDisposition.attachment().filename(safeName).build().toString())
                .contentType(MediaType.APPLICATION_OCTET_STREAM)
                .body(resource);
    }

    private Path uploadRoot() {
        return Path.of(uploadDir).toAbsolutePath().normalize();
    }

    private String normalizeExtension(String extension) {
        return StringUtils.hasText(extension) ? extension.toLowerCase(Locale.ROOT) : "";
    }

    private EmbeddedCover extractFlacCover(Path file) throws IOException {
        try (InputStream raw = Files.newInputStream(file);
             DataInputStream input = new DataInputStream(raw)) {
            byte[] magic = input.readNBytes(4);
            if (!Arrays.equals(magic, new byte[]{'f', 'L', 'a', 'C'})) {
                return null;
            }

            EmbeddedCover firstCover = null;
            boolean lastBlock = false;
            while (!lastBlock) {
                int header = input.read();
                if (header < 0) {
                    return firstCover;
                }
                lastBlock = (header & 0x80) != 0;
                int blockType = header & 0x7f;
                int length = readUInt24(input);
                if (length < 0) {
                    return firstCover;
                }

                if (blockType != FLAC_PICTURE_BLOCK_TYPE) {
                    input.skipNBytes(length);
                    continue;
                }

                if (length > MAX_COVER_BYTES) {
                    input.skipNBytes(length);
                    continue;
                }

                EmbeddedCover cover = parsePictureBlock(input.readNBytes(length));
                if (cover != null && cover.pictureType() == FRONT_COVER_TYPE) {
                    return cover;
                }
                if (firstCover == null) {
                    firstCover = cover;
                }
            }
            return firstCover;
        }
    }

    private EmbeddedCover parsePictureBlock(byte[] block) throws IOException {
        try (DataInputStream input = new DataInputStream(new ByteArrayInputStream(block))) {
            int pictureType = input.readInt();
            int mimeLength = input.readInt();
            if (mimeLength < 0 || mimeLength > block.length) {
                return null;
            }
            String mimeType = new String(input.readNBytes(mimeLength), java.nio.charset.StandardCharsets.US_ASCII)
                    .toLowerCase(Locale.ROOT);

            int descriptionLength = input.readInt();
            if (descriptionLength < 0 || descriptionLength > block.length) {
                return null;
            }
            input.skipNBytes(descriptionLength);
            input.skipNBytes(16);

            int imageLength = input.readInt();
            if (imageLength <= 0 || imageLength > MAX_COVER_BYTES || imageLength > input.available()) {
                return null;
            }
            String extension = imageExtension(mimeType);
            if (extension == null) {
                return null;
            }
            return new EmbeddedCover(pictureType, extension, input.readNBytes(imageLength));
        }
    }

    private int readUInt24(DataInputStream input) throws IOException {
        int first = input.read();
        int second = input.read();
        int third = input.read();
        if (first < 0 || second < 0 || third < 0) {
            return -1;
        }
        return (first << 16) | (second << 8) | third;
    }

    private String imageExtension(String mimeType) {
        return switch (mimeType) {
            case "image/jpeg", "image/jpg" -> "jpg";
            case "image/png" -> "png";
            case "image/webp" -> "webp";
            case "image/gif" -> "gif";
            case "image/bmp" -> "bmp";
            default -> null;
        };
    }

    private record EmbeddedCover(int pictureType, String extension, byte[] bytes) {
    }
}
