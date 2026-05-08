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
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

@RestController
@RequestMapping("/file")
public class FileController {

    private static final int FLAC_PICTURE_BLOCK_TYPE = 6;
    private static final int FRONT_COVER_TYPE = 3;
    private static final int MAX_COVER_BYTES = 20 * 1024 * 1024;
    private static final long MAX_IMAGE_BYTES = 10L * 1024 * 1024;
    private static final long MAX_AUDIO_BYTES = 120L * 1024 * 1024;
    private static final long MAX_VIDEO_BYTES = 300L * 1024 * 1024;
    private static final long MAX_TEXT_BYTES = 2L * 1024 * 1024;
    private static final long MAX_DOC_BYTES = 30L * 1024 * 1024;
    private static final int SIGNATURE_BYTES = 16;

    private static final Set<String> ALLOWED_EXTENSIONS = Set.of(
            "jpg", "jpeg", "png", "gif", "webp", "bmp",
            "mp3", "wav", "ogg", "flac", "aac",
            "mp4", "webm",
            "txt", "lrc", "larc", "pdf", "doc", "docx", "xls", "xlsx"
    );

    private static final Set<String> IMAGE_EXTENSIONS = Set.of("jpg", "jpeg", "png", "gif", "webp", "bmp");
    private static final Set<String> AUDIO_EXTENSIONS = Set.of("mp3", "wav", "ogg", "flac", "aac");
    private static final Set<String> VIDEO_EXTENSIONS = Set.of("mp4", "webm");
    private static final Set<String> TEXT_EXTENSIONS = Set.of("txt", "lrc", "larc");
    private static final Set<String> DOC_EXTENSIONS = Set.of("pdf", "doc", "docx", "xls", "xlsx");

    private static final Map<String, Set<String>> MIME_PREFIXES = Map.ofEntries(
            Map.entry("jpg", Set.of("image/jpeg")),
            Map.entry("jpeg", Set.of("image/jpeg")),
            Map.entry("png", Set.of("image/png")),
            Map.entry("gif", Set.of("image/gif")),
            Map.entry("webp", Set.of("image/webp")),
            Map.entry("bmp", Set.of("image/bmp", "image/x-ms-bmp")),
            Map.entry("mp3", Set.of("audio/mpeg", "audio/mp3", "application/octet-stream")),
            Map.entry("wav", Set.of("audio/wav", "audio/x-wav", "audio/vnd.wave", "application/octet-stream")),
            Map.entry("ogg", Set.of("audio/ogg", "application/ogg", "application/octet-stream")),
            Map.entry("flac", Set.of("audio/flac", "audio/x-flac", "application/octet-stream")),
            Map.entry("aac", Set.of("audio/aac", "audio/x-aac", "application/octet-stream")),
            Map.entry("mp4", Set.of("video/mp4", "application/octet-stream")),
            Map.entry("webm", Set.of("video/webm", "application/octet-stream")),
            Map.entry("txt", Set.of("text/plain", "application/octet-stream")),
            Map.entry("lrc", Set.of("text/plain", "application/octet-stream")),
            Map.entry("larc", Set.of("text/plain", "application/octet-stream")),
            Map.entry("pdf", Set.of("application/pdf", "application/octet-stream")),
            Map.entry("doc", Set.of("application/msword", "application/octet-stream")),
            Map.entry("docx", Set.of("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/zip", "application/octet-stream")),
            Map.entry("xls", Set.of("application/vnd.ms-excel", "application/octet-stream")),
            Map.entry("xlsx", Set.of("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "application/zip", "application/octet-stream"))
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
        UploadValidation validation = validateUpload(file, extension);
        if (!validation.valid()) {
            return R.error(400, validation.message());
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

    private UploadValidation validateUpload(MultipartFile file, String extension) throws IOException {
        long maxBytes = maxBytesFor(extension);
        if (file.getSize() > maxBytes) {
            return UploadValidation.invalid("file too large for " + extension + ", max " + (maxBytes / 1024 / 1024) + "MB");
        }

        String contentType = normalizeContentType(file.getContentType());
        Set<String> allowedTypes = MIME_PREFIXES.getOrDefault(extension, Set.of());
        if (!contentType.isEmpty() && !allowedTypes.isEmpty() && allowedTypes.stream().noneMatch(contentType::startsWith)) {
            return UploadValidation.invalid("file content type does not match extension");
        }

        byte[] header;
        try (InputStream input = file.getInputStream()) {
            header = input.readNBytes(SIGNATURE_BYTES);
        }
        if (!looksLikeExtension(header, extension)) {
            return UploadValidation.invalid("file signature does not match extension");
        }
        return UploadValidation.ok();
    }

    private long maxBytesFor(String extension) {
        if (IMAGE_EXTENSIONS.contains(extension)) {
            return MAX_IMAGE_BYTES;
        }
        if (AUDIO_EXTENSIONS.contains(extension)) {
            return MAX_AUDIO_BYTES;
        }
        if (VIDEO_EXTENSIONS.contains(extension)) {
            return MAX_VIDEO_BYTES;
        }
        if (TEXT_EXTENSIONS.contains(extension)) {
            return MAX_TEXT_BYTES;
        }
        if (DOC_EXTENSIONS.contains(extension)) {
            return MAX_DOC_BYTES;
        }
        return MAX_DOC_BYTES;
    }

    private String normalizeContentType(String contentType) {
        return contentType == null ? "" : contentType.toLowerCase(Locale.ROOT).trim();
    }

    private boolean looksLikeExtension(byte[] header, String extension) {
        if (TEXT_EXTENSIONS.contains(extension)) {
            return true;
        }
        if ("jpg".equals(extension) || "jpeg".equals(extension)) {
            return startsWith(header, 0xff, 0xd8, 0xff);
        }
        if ("png".equals(extension)) {
            return startsWith(header, 0x89, 'P', 'N', 'G', 0x0d, 0x0a, 0x1a, 0x0a);
        }
        if ("gif".equals(extension)) {
            return startsWithAscii(header, "GIF87a") || startsWithAscii(header, "GIF89a");
        }
        if ("webp".equals(extension)) {
            return startsWithAscii(header, "RIFF") && asciiAt(header, 8, "WEBP");
        }
        if ("bmp".equals(extension)) {
            return startsWithAscii(header, "BM");
        }
        if ("mp3".equals(extension)) {
            return startsWithAscii(header, "ID3") || (header.length >= 2 && (header[0] & 0xff) == 0xff && ((header[1] & 0xe0) == 0xe0));
        }
        if ("wav".equals(extension)) {
            return startsWithAscii(header, "RIFF") && asciiAt(header, 8, "WAVE");
        }
        if ("ogg".equals(extension)) {
            return startsWithAscii(header, "OggS");
        }
        if ("flac".equals(extension)) {
            return startsWithAscii(header, "fLaC");
        }
        if ("aac".equals(extension)) {
            return header.length >= 2 && (header[0] & 0xff) == 0xff && ((header[1] & 0xf0) == 0xf0);
        }
        if ("mp4".equals(extension)) {
            return asciiAt(header, 4, "ftyp");
        }
        if ("webm".equals(extension)) {
            return startsWith(header, 0x1a, 0x45, 0xdf, 0xa3);
        }
        if ("pdf".equals(extension)) {
            return startsWithAscii(header, "%PDF");
        }
        if ("docx".equals(extension) || "xlsx".equals(extension)) {
            return startsWithAscii(header, "PK");
        }
        if ("doc".equals(extension) || "xls".equals(extension)) {
            return startsWith(header, 0xd0, 0xcf, 0x11, 0xe0);
        }
        return false;
    }

    private boolean startsWithAscii(byte[] bytes, String prefix) {
        if (bytes.length < prefix.length()) {
            return false;
        }
        for (int i = 0; i < prefix.length(); i += 1) {
            if (bytes[i] != (byte) prefix.charAt(i)) {
                return false;
            }
        }
        return true;
    }

    private boolean asciiAt(byte[] bytes, int offset, String expected) {
        if (bytes.length < offset + expected.length()) {
            return false;
        }
        for (int i = 0; i < expected.length(); i += 1) {
            if (bytes[offset + i] != (byte) expected.charAt(i)) {
                return false;
            }
        }
        return true;
    }

    private boolean startsWith(byte[] bytes, int... expected) {
        if (bytes.length < expected.length) {
            return false;
        }
        List<Integer> values = new ArrayList<>(expected.length);
        for (int value : expected) {
            values.add(value & 0xff);
        }
        for (int i = 0; i < values.size(); i += 1) {
            if ((bytes[i] & 0xff) != values.get(i)) {
                return false;
            }
        }
        return true;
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

    private record UploadValidation(boolean valid, String message) {
        private static UploadValidation ok() {
            return new UploadValidation(true, "");
        }

        private static UploadValidation invalid(String message) {
            return new UploadValidation(false, message);
        }
    }
}
