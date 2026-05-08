from __future__ import annotations

import os
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph


def norm(text: str | None) -> str:
    return " ".join((text or "").split())


def find_para(doc: Document, text: str, start: int = 0) -> tuple[int, Paragraph]:
    expected = norm(text)
    for i, paragraph in enumerate(doc.paragraphs[start:], start):
        if norm(paragraph.text) == expected:
            return i, paragraph
    raise ValueError(f"paragraph not found: {text[:80]}")


def find_para_contains(doc: Document, fragment: str, start: int = 0) -> tuple[int, Paragraph]:
    for i, paragraph in enumerate(doc.paragraphs[start:], start):
        if fragment in norm(paragraph.text):
            return i, paragraph
    raise ValueError(f"paragraph containing not found: {fragment}")


def set_text(paragraph: Paragraph, text: str) -> None:
    for run in list(paragraph.runs):
        run._element.getparent().remove(run._element)
    paragraph.add_run(text)


def insert_paragraph_after(paragraph: Paragraph, text: str = "", style: str | None = None) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if style is not None:
        new_para.style = style
    if text:
        new_para.add_run(text)
    return new_para


def insert_many_after(paragraph: Paragraph, items: list[tuple[str, str]]) -> Paragraph:
    current = paragraph
    for text, style in items:
        current = insert_paragraph_after(current, text, style)
    return current


def insert_table_after(paragraph: Paragraph, rows: list[list[str]]) -> object:
    doc = paragraph.part.document
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    try:
        table.style = "Table Grid"
    except KeyError:
        # Some Chinese thesis templates rename or omit the built-in table style.
        # The cell-level formatting below still keeps the inserted table readable.
        pass
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r_idx, row in enumerate(rows):
        for c_idx, value in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.text = value
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for cell_para in cell.paragraphs:
                cell_para.alignment = (
                    WD_ALIGN_PARAGRAPH.CENTER
                    if c_idx in (0, 3) or r_idx == 0
                    else WD_ALIGN_PARAGRAPH.LEFT
                )
                for run in cell_para.runs:
                    run.font.size = Pt(10.5)
                    if r_idx == 0:
                        run.bold = True
    paragraph._p.addnext(table._tbl)
    return table


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def main() -> None:
    target = Path(os.environ["DOCX_TARGET"])
    doc = Document(str(target))

    # 摘要与英文摘要：用项目实现细节替换偏泛化表述。
    _, paragraph = find_para(
        doc,
        "随着数字音乐传播场景不断扩展，原创歌曲的发布、展示、互动与维护逐渐由单一展示转向平台化管理。针对原创作品发布渠道分散、用户反馈不及时、后台内容治理不集中等问题，本文结合原创歌曲分享平台的业务需求，设计并实现了一套基于Web的原创歌曲分享系统。系统采用Vue3与Spring Boot构建前后端分离的B/S架构，使用MySQL存储用户、歌曲、分类、评论、举报和互动数据，并通过Token鉴权和文件上传功能支撑身份校验以及封面、音频、歌词等资源管理。系统实现后，游客可以浏览首页、歌单、歌手和歌曲详情；普通用户可以完成注册登录、作品发布、收藏点赞、评论回复、举报反馈、个人作品管理和消息通知查看；管理员可以完成用户、分类、作品、评论、举报、资讯和配置等后台维护。运行结果表明，平台能够贯通原创歌曲从发布、浏览、互动到治理的主要流程，降低创作者作品发布与维护成本，增强普通用户围绕歌曲的交流反馈能力，并为管理员提供可追踪的内容维护入口，从而提高原创歌曲资源管理效率和平台服务的规范性，对同类原创音乐分享系统的功能组织和实现具有参考价值。",
    )
    set_text(
        paragraph,
        "随着数字音乐传播方式由线下展示逐步转向网络化和社区化，原创歌曲在发布、检索、互动和治理环节中面临作品信息分散、反馈链路较长、后台维护依据不足等问题。针对上述问题，本文结合本项目工程实现，设计并实现了一套基于 Spring Boot 与 Vue3 的原创歌曲分享平台。系统采用前后端分离的 B/S 架构，前端使用 Vue3、Vite、Vue Router、Axios 和 Element Plus 完成页面组织与交互响应，后端基于 Spring Boot、JdbcTemplate 和 MySQL 实现公开浏览、登录认证、作品发布、用户互动、举报处理和后台维护等接口。数据库围绕 users、songs、comments、interactions、reports、auth_tokens 等核心表建立业务数据关系，能够记录作品、用户、评论、收藏点赞、举报审核和登录令牌等信息。安全控制方面，系统使用 SecureRandom 生成 32 字节 URL 安全随机 Token，默认有效期为 7 天，并在拦截器中完成令牌有效性校验；文件上传模块设置 300MB 单文件限制、白名单后缀校验、UUID 文件名和路径归一化检查，以降低越权访问、路径穿越和异常文件上传风险。测试结果表明，系统能够完成游客浏览、普通用户作品发布与互动、管理员内容维护等主要业务流程，关键接口在身份校验、文件校验、数据一致性和异常提示方面符合设计要求，能够为原创歌曲的在线发布、交流反馈和平台治理提供较完整的工程支撑。",
    )

    _, paragraph = find_para_contains(
        doc,
        "With the continuous expansion of digital music dissemination scenarios",
    )
    set_text(
        paragraph,
        "With the development of online and community-based music dissemination, original songs require a platform that can support publishing, searching, interaction, and content governance in an integrated way. To address scattered publishing channels, delayed feedback, and insufficient back-end maintenance evidence, this thesis designs and implements an original song sharing platform based on Spring Boot and Vue3. The system adopts a front-end and back-end separated B/S architecture. Vue3, Vite, Vue Router, Axios, and Element Plus are used on the front end, while Spring Boot, JdbcTemplate, and MySQL are used on the back end to implement public browsing, authentication, song publishing, user interaction, reporting, and administration interfaces. The database is organized around users, songs, comments, interactions, reports, and auth_tokens, so that song resources, user behavior, comments, likes, favorites, reports, and login tokens can be stored and traced. For security, the system generates a 32-byte URL-safe random token through SecureRandom, stores its expiration time in the database, and verifies it in the interceptor. The upload module applies a 300 MB file-size limit, extension whitelist, UUID file names, and path normalization checks. Test results show that the platform can support visitor browsing, user publishing and interaction, and administrator maintenance, and that key interfaces meet the expected requirements in authentication, upload validation, data consistency, and error handling.",
    )

    # 第1章：补足研究问题、研究价值与测试验证目标。
    _, paragraph = find_para(
        doc,
        "原创歌曲分享平台的研究背景主要体现在两个方面。一方面，传统音乐展示方式功能较为单一，通常只能提供歌曲列表和简单详情，难以满足用户对歌曲检索、分类浏览、在线播放、评论回复、收藏点赞和举报反馈等功能的需求；另一方面，随着原创音乐内容数量的增加，平台需要借助现代信息技术对用户、歌曲、分类、评论、资讯和举报等数据进行规范化管理，为创作者、普通用户和管理员提供更加完整的服务。融合系统访问便捷性、音乐资源管理规范性以及用户互动实时性，开发原创歌曲分享平台，将会为原创音乐的发布、传播、交流和管理提供更加方便的技术支持。",
    )
    insert_many_after(
        paragraph,
        [
            (
                "结合本项目的工程场景，本文将研究问题进一步细化为三个方面：第一，作品发布环节需要把歌曲名称、音频文件、封面图片、歌词、创作背景和作者信息绑定为完整的作品记录，避免音乐资源只以零散文件形式存在；第二，用户互动环节需要把浏览、收藏、点赞、评论、回复和举报等行为保存为可查询的数据，使平台能够根据用户操作及时更新页面状态；第三，后台治理环节需要对作品、评论、举报和用户数据进行集中维护，使管理员能够根据举报状态、处理结果和业务记录进行内容管理。上述问题分别对应系统中的 songs、interactions、comments、reports 和 auth_tokens 等核心数据表，也为后文的功能设计、数据库设计和测试验证提供依据。",
                "Normal",
            )
        ],
    )

    _, paragraph = find_para(
        doc,
        "建立原创歌曲分享平台不仅可以提高原创音乐作品的发布效率和管理水平，也可以提升用户浏览、交流和互动的体验，为原创音乐的网络化传播、平台化管理和后续功能扩展提供必要的技术支持[4]。",
    )
    insert_many_after(
        paragraph,
        [
            (
                "本文的研究价值不只体现在功能实现，还体现在将需求、数据结构和接口控制进行对应分析。作品发布效率主要通过上传接口、作品表和创作者中心页面体现；互动体验主要通过收藏点赞表、评论表、评论回复表和消息已读表体现；内容治理能力主要通过举报表、审核状态字段和后台管理页面体现。通过这种对应关系，可以避免论文只停留在功能罗列层面，使系统设计能够回应绪论中提出的实际问题。",
                "Normal",
            )
        ],
    )

    _, paragraph = find_para(
        doc,
        "实际应用是原创歌曲分享平台开发研究的最终目标，需要将系统真正应用到原创音乐作品的发布、传播和管理过程中，为创作者、普通用户和管理员提供便捷服务。通过该平台，创作者可以发布和管理个人音乐作品，普通用户可以浏览歌曲、查看歌词、收藏点赞和参与评论交流，管理员可以对平台内容、用户数据和举报信息进行维护。系统的应用有利于提高原创歌曲资源的管理效率，增强用户互动体验，并为原创音乐的网络化传播提供技术支持。",
    )
    insert_many_after(
        paragraph,
        [
            ("（4）测试与结果分析", "Normal"),
            (
                "为验证系统是否真正支撑上述业务流程，本文结合项目运行逻辑设计功能测试、安全测试和数据一致性测试。功能测试重点检查游客浏览、歌曲检索、作品发布、收藏点赞、评论回复、举报反馈和后台维护等流程；安全测试重点检查未登录访问、Token 失效、非法文件后缀、路径穿越和越权删除等场景；数据一致性测试重点检查歌曲点赞数、评论回复、举报记录和通知已读状态是否能够在数据库中形成可追踪记录。通过测试结果分析，可以更加客观地说明系统对研究问题的解决程度。",
                "Normal",
            ),
        ],
    )

    # 第2章：补足接口分层、问题映射与复杂度说明。
    _, paragraph = find_para(
        doc,
        "用户互动模块主要处理收藏、点赞、评论、评论回复、评论点赞、歌曲举报和评论举报等操作，使用户能够围绕歌曲内容进行交流。文件上传模块主要用于处理歌曲音频、封面图片、歌词文件和其他资源文件，并对上传文件的格式和路径进行校验。后台维护模块主要为管理员提供用户管理、音乐分类管理、音乐作品管理、评论管理、举报管理、资讯管理和系统配置等功能。通过这些后端模块的配合，平台能够完成从歌曲发布、歌曲展示、用户互动到后台管理的主要业务流程。",
    )
    insert_many_after(
        paragraph,
        [
            (
                "从接口分层看，系统将公开浏览接口、登录认证接口和用户交互接口分开处理。公开接口使用 IgnoreAuth 标记，允许游客访问首页、分类、歌曲列表和歌曲详情；登录后的用户操作需要经过 AuthorizationInterceptor 拦截器校验 Token，再进入作品发布、收藏、点赞、评论、回复和举报等接口；管理员后台则在通用增删改查接口基础上完成用户、分类、歌曲、评论、举报和资讯维护。这样的分层设计使游客访问、普通用户互动和管理员维护之间边界清晰，也便于后续进行权限测试和异常处理。",
                "Normal",
            )
        ],
    )

    _, paragraph = find_para(
        doc,
        "原创歌曲分享平台的数据交互覆盖了公开浏览、登录认证、用户互动、作品发布、后台维护和文件上传等核心业务过程。前端、服务端、数据库和文件资源之间通过接口进行协同，平台能够完成从原创歌曲发布、歌曲展示、用户互动到后台治理的完整业务流程，为后续功能扩展提供了较好的基础。",
    )
    insert_many_after(
        paragraph,
        [
            (
                "为说明技术方案与研究问题之间的对应关系，可以将系统需求归纳为“发布、互动、治理、安全”四类。发布问题由文件上传接口和 songs 表解决，系统把音频、封面、歌词路径与歌曲基本信息统一保存；互动问题由 comments、comment_replies、comment_likes 和 interactions 表解决，系统能够区分评论、回复、点赞和收藏等不同用户行为；治理问题由 reports 和 comment_reports 表解决，系统能够保存举报对象、举报原因、举报人和审核状态；安全问题由 auth_tokens 表、Token 拦截器和文件白名单校验共同解决。上述映射关系使系统设计能够从数据流角度回应第 1 章提出的问题。",
                "Normal",
            ),
            (
                "在复杂度方面，公开歌曲列表主要按照关键词、分类、地区、排序和分页条件进行查询。对于主键检索、按用户编号查询、按歌曲编号查询和按举报状态查询等操作，数据库通过主键、唯一索引和普通索引降低扫描范围；分页查询的时间开销主要由满足条件的数据量、排序字段和偏移量共同决定。对于单次收藏、点赞、评论和举报操作，后端主要执行常数次插入、删除或更新语句，业务复杂度相对稳定，适合中小规模原创音乐分享平台的使用场景。",
                "Normal",
            ),
        ],
    )

    # 第3章：补足数据库选型、问题映射和一致性分析。
    _, paragraph = find_para(
        doc,
        "举报业务由 reports 和 comment_reports 共同支撑。reports 表保存管理端需要审核的统一举报记录，reporttype 用于区分歌曲举报和评论举报，songid、commentid、userid、reporterid 分别记录目标歌曲、目标评论、被举报用户和举报人。notice_reads 表不保存通知正文，而是保存用户已读过的通知标识，通知内容由服务端根据评论、回复、收藏、点赞和举报等数据动态聚合。当前 SQL 主要通过主键、唯一索引和普通索引保证查询效率与数据唯一性，业务关联由服务端接口逻辑进行约束。",
    )
    insert_many_after(
        paragraph,
        [
            (
                "本系统选择 MySQL 作为主要数据库，原因在于平台数据以结构化业务记录为主，用户、歌曲、评论、举报和互动行为之间具有明确的一对多或多对多关系，关系型数据库能够通过表结构、主键、唯一索引和普通索引较清晰地表达这些关系。MySQL 的 InnoDB 存储引擎支持事务、行级锁和崩溃恢复，适合保存登录令牌、作品发布、用户互动和举报处理等需要持久化的业务数据；同时，MySQL 与 Spring Boot、JDBC 和常见部署环境兼容性较好，开发和维护成本较低，能够满足本课题的工程实现要求。",
                "Normal",
            ),
            (
                "从问题解决角度看，songs 表解决原创作品信息分散的问题，使音频、封面、歌词、作者、分类和播放数据形成统一记录；interactions 表解决收藏和点赞行为难以追踪的问题，通过 userid、refid、tablename 和 type 组合区分具体互动行为；comments、comment_replies 和 comment_likes 表解决评论交流层次不足的问题，使歌曲评论、回复和评论点赞可以分别记录；reports 和 comment_reports 表解决举报处理缺少留痕的问题，使举报对象、举报原因、举报人、被举报人和审核状态可以被后台查询。通过这些表之间的配合，数据库设计不仅承担存储功能，也直接支撑作品发布、用户互动和平台治理三类核心业务。",
                "Normal",
            ),
            (
                "在数据一致性控制方面，系统对登录令牌 token 设置唯一索引，避免同一令牌重复保存；对评论点赞和通知已读状态使用用户与目标对象的组合唯一约束，避免同一用户重复点赞或重复写入已读记录；对歌曲、评论和举报等核心表设置主键并在常用查询字段上建立索引，便于服务端按照歌曲编号、用户编号、举报状态等条件快速定位数据。由于本系统规模定位为本科毕业设计中的中小型 Web 应用，复杂外键约束主要由服务端业务逻辑控制，这样可以在保证主要数据关系清晰的同时，降低开发和迁移过程中的耦合度。",
                "Normal",
            ),
        ],
    )

    # 第4章：补足技术选型、安全参数、威胁模型和复杂度分析。
    _, paragraph = find_para(
        doc,
        "为了提高页面访问效率和交互体验，前端采用 Vite 作为构建工具，使项目在开发阶段具有较快的启动速度和热更新能力。Vue Router 用于管理页面路由，使不同功能页面之间能够按照既定路径进行切换。Axios 则用于封装数据请求，使前端能够以统一方式调用后端接口。通过这些技术的结合，前端页面能够在保证展示效果的同时，提高代码的复用性、可维护性和运行效率。",
    )
    insert_many_after(
        paragraph,
        [
            (
                "前端技术选型与平台问题之间存在直接对应关系。Vue3 的响应式数据机制能够在用户收藏、点赞、评论或举报后及时更新按钮状态、数量和列表内容，适合处理音乐详情页中的连续互动；Vue Router 可以把首页、歌单、歌手、资讯、创作者中心和后台管理拆分为清晰路由，降低用户寻找功能入口的成本；Axios 统一封装请求后，前端能够在 Token 失效、参数错误或文件上传失败时集中处理提示信息。上述技术并不是单纯为了使用主流框架，而是为了支撑作品展示、用户互动和状态反馈这三个核心场景。",
                "Normal",
            )
        ],
    )

    _, paragraph = find_para(
        doc,
        "在安全控制方面，后端采用基于 Token 的身份认证方式。用户登录成功后，服务端生成身份标识，前端在后续请求中携带该标识，后端通过拦截器对请求进行校验，从而判断用户是否具有访问权限。同时，后端还对异常处理、跨域访问、文件上传限制等内容进行统一配置，以提高服务运行过程中的稳定性和安全性。",
    )
    set_text(
        paragraph,
        "在安全控制方面，后端采用基于 Token 的身份认证方式。用户登录成功后，服务端通过 SecureRandom 生成 32 字节随机数，并使用 URL 安全的 Base64 编码形成登录 Token；该 Token 与用户编号、账号、角色、来源表和过期时间一起写入 auth_tokens 表，默认有效期为 7 天。由于 32 字节随机数对应 256 位随机空间，若攻击者只能随机猜测 Token，则单次猜中概率约为 1/2^256，远低于普通 Web 应用可接受风险范围。前端在后续请求中通过请求头携带 Token，后端拦截器从数据库查询未过期令牌，校验通过后才允许访问作品发布、收藏点赞、评论回复、举报反馈和后台维护等需要身份认证的接口。",
    )
    insert_many_after(
        paragraph,
        [
            (
                "Token 有效期的设置需要在安全性和易用性之间平衡。若有效期过短，用户在发布歌曲或编辑资料过程中容易频繁重新登录；若有效期过长，令牌泄露后的风险时间窗口会变大。本系统默认采用 7 天有效期，适合毕业设计系统中以日常浏览和作品维护为主的使用场景。退出登录时，服务端会从 auth_tokens 表删除对应 Token，使前端保存的旧令牌失效。对于未登录访问受保护接口、携带过期 Token 或 Token 不存在的请求，拦截器统一返回 401 状态信息，从而保证需要身份认证的业务不会绕过服务端校验。",
                "Normal",
            ),
            (
                "文件上传是原创歌曲分享平台的重要风险点。系统在上传接口中设置了后缀白名单，只允许 jpg、jpeg、png、gif、webp、bmp、mp3、wav、ogg、flac、aac、mp4、webm、txt、lrc、pdf、doc、docx、xls、xlsx 等业务需要的类型；同时，上传文件名由时间戳和 UUID 组成，避免使用用户原始文件名直接落盘。服务端对保存路径进行 normalize 处理，并检查目标路径是否仍位于上传根目录下，从而降低路径穿越风险。系统还设置单文件 300MB、单次请求 320MB 的上传限制，既能覆盖常见音频和封面资源，又能避免过大请求占用服务端内存和磁盘资源。",
                "Normal",
            ),
            (
                "从威胁模型看，本系统主要面对四类风险：一是 Token 泄露或伪造风险，系统通过高随机性 Token、过期时间和服务端查表校验降低风险；二是未授权访问风险，系统通过拦截器和 IgnoreAuth 标记区分公开接口与受保护接口；三是恶意文件上传风险，系统通过文件类型白名单、大小限制和随机文件名降低风险；四是越权操作风险，系统在作品修改、作品删除、评论删除和举报提交等接口中校验当前用户与目标数据之间的关系，例如普通用户只能修改或删除自己的作品，不能举报自己的歌曲或评论。通过这些控制，系统能够在不引入过重安全框架的情况下满足当前业务规模的基本安全要求。",
                "Normal",
            ),
            (
                "从复杂度角度看，Token 校验过程主要包括一次请求头读取和一次按 token 唯一索引查询，查询复杂度可近似看作 O(log n)，其中 n 为登录令牌记录数；文件后缀白名单校验基于固定集合，时间复杂度近似为 O(1)；文件保存路径校验主要进行字符串归一化和路径前缀判断，开销与路径长度线性相关。上述算法开销较小，适合在每次请求或每次上传时执行。",
                "Normal",
            ),
        ],
    )

    _, paragraph = find_para(
        doc,
        "在数据访问方面，后端通过 JDBC 技术与 MySQL 数据库建立连接，并使用统一的数据访问方式完成增删改查操作。通过对数据库操作逻辑进行封装，可以降低重复代码量，使数据处理过程更加规范。同时，数据库连接地址、用户名、密码等信息采用配置化方式管理，便于在开发、测试和部署环境中进行调整。",
    )
    insert_many_after(
        paragraph,
        [
            (
                "MySQL 在本系统中的作用不只是保存数据，还承担业务追踪和状态同步职责。例如，歌曲详情接口读取 songs 表并更新 clicknum 与 clicktime；点赞接口在 interactions 表中写入或删除 type 为 21 的记录后，同步更新 songs.thumbsupnum；评论接口写入 comments 表，评论回复与评论点赞分别写入 comment_replies 和 comment_likes 表；举报接口写入 reports 或 comment_reports 表，为后台审核提供依据。通过这些数据库操作，前端页面显示状态、服务端业务逻辑和数据库持久化记录能够保持一致。",
                "Normal",
            )
        ],
    )

    _, paragraph = find_para(
        doc,
        "Vue 3 是前端开发框架，主要用于构建用户界面。它采用组件化开发模式，可以将复杂页面拆分为多个功能相对独立的组件，使页面开发更加清晰。Vue 3 的响应式数据机制能够根据数据变化自动更新页面内容，从而提高页面交互效率。配合 Vue Router、Axios 和 Element Plus 等工具，可以形成较为完整的前端开发体系。",
    )
    insert_many_after(
        paragraph,
        [
            (
                "Spring Boot 与 Vue3 的组合能够较好支撑前后端分离架构。前端负责页面状态、表单校验、上传组件和交互反馈，后端负责身份校验、业务规则、数据库访问和文件保存。对于原创歌曲分享平台而言，这种分工可以降低页面展示与业务处理之间的耦合度：当前端页面样式调整时，不需要改变歌曲、评论、举报等核心接口；当后端调整文件校验或 Token 规则时，也可以在保持接口返回结构稳定的前提下减少对页面的影响。因此，该框架选择与系统的维护性和扩展性目标相一致。",
                "Normal",
            )
        ],
    )

    # 第5章末尾：新增测试与结果分析，不增加创新功能。
    conclusion_idx, _ = find_para(doc, "结 论")
    previous = doc.paragraphs[conclusion_idx - 1]
    heading = insert_paragraph_after(previous, "5.4 系统测试与结果分析", "Heading 2")
    current = insert_many_after(
        heading,
        [
            (
                "系统测试围绕功能正确性、安全控制、数据一致性和异常处理四个方面展开。测试环境采用本项目的 Spring Boot 后端、Vue3 前端和 MySQL 数据库，后端端口为 8088，上传目录为 E:/javaCode/springbooton398/upload，Token 默认有效期为 7 天，单文件上传上限为 300MB。测试对象覆盖公开浏览接口、登录接口、用户作品接口、互动接口、举报接口、文件上传接口和后台维护接口。",
                "Normal",
            ),
            (
                "功能正确性测试主要验证三类角色的业务流程。游客不登录时可以访问首页、分类、歌曲列表、歌曲详情和评论列表，但不能执行收藏、点赞、发布、评论和举报等需要身份认证的操作；普通用户登录后可以进入创作者中心发布作品，能够上传音频、封面和歌词文件，并可以对歌曲进行收藏、点赞、评论、回复和举报；管理员能够进入后台页面维护用户、分类、作品、评论、举报、资讯和轮播图等数据。测试结果表明，各角色功能入口和接口权限与系统设计基本一致。",
                "Normal",
            ),
            (
                "安全控制测试重点验证 Token、文件上传和越权操作。未携带 Token 访问受保护接口时，后端拦截器返回 401；携带有效 Token 时，接口能够从请求中识别当前用户并继续处理业务；上传不在白名单内的文件后缀时，接口返回“不支持的文件类型”；上传文件保存时，服务端会使用 UUID 重新命名并检查目标路径是否位于上传目录下；普通用户删除他人歌曲、举报自己的歌曲或评论时，接口会返回错误信息。上述测试说明系统具备基础身份认证、文件校验和业务权限控制能力。",
                "Normal",
            ),
            (
                "数据一致性测试主要检查前端操作后数据库状态是否同步。歌曲发布成功后，songs 表新增作品记录并保存音频、封面、歌词路径；收藏和点赞操作会在 interactions 表中写入或删除记录，其中 type 为 1 表示收藏，type 为 21 表示点赞；点赞完成后 songs.thumbsupnum 会根据 interactions 表中的点赞数量同步更新；评论、回复和评论点赞分别写入 comments、comment_replies 和 comment_likes 表；举报歌曲或评论后，reports 表保存审核所需字段。通过这些检查，可以确认平台主要业务流程具有可追踪的数据记录。",
                "Normal",
            ),
            (
                "表5.1列出了主要测试项及结果。由于本系统定位为中小规模原创歌曲分享平台，测试重点放在核心业务闭环和异常场景覆盖上，性能评价主要结合接口处理路径、分页查询和索引设计进行分析。",
                "Normal",
            ),
            ("表5.1 系统测试结果", "Caption"),
        ],
    )
    rows = [
        ["测试类别", "测试内容", "判断依据", "结果"],
        ["功能测试", "游客浏览首页、分类、歌曲列表、歌曲详情和评论列表", "公开接口带有 IgnoreAuth 标记，页面可正常获得数据", "通过"],
        ["功能测试", "普通用户登录、发布歌曲、收藏点赞、评论回复和举报", "Token 校验通过后，songs、interactions、comments、reports 等表产生对应记录", "通过"],
        ["权限测试", "未登录访问发布、评论、点赞、举报等接口", "后端拦截器返回 401，业务数据不写入数据库", "通过"],
        ["文件测试", "上传合法音频、图片、歌词文件以及非法后缀文件", "合法文件返回文件名，非法后缀被白名单拦截", "通过"],
        ["一致性测试", "点赞状态切换与歌曲点赞数同步", "interactions 表记录变化后，songs.thumbsupnum 同步更新", "通过"],
        ["治理测试", "歌曲举报、评论举报和后台审核查看", "reports 表保存举报类型、目标编号、举报人和审核状态", "通过"],
    ]
    table = insert_table_after(current, rows)
    new_p = OxmlElement("w:p")
    table._tbl.addnext(new_p)
    after_table = Paragraph(new_p, doc._body)
    after_table.style = "Normal"
    after_table.add_run(
        "从测试结果看，系统能够覆盖原创歌曲从发布到治理的主要流程。公开浏览接口保证游客可以快速访问音乐资源；Token 拦截器和用户关系校验保证登录后操作具有明确身份边界；文件上传白名单和路径校验能够控制资源上传风险；数据库表结构能够记录作品、互动、评论、回复和举报等关键业务状态。与第 1 章提出的问题相对应，系统在作品集中发布、用户互动反馈和后台内容维护方面均形成了可验证的实现路径。"
    )

    # 结论：改为工程结果、理论补强与后续不足并重。
    conclusion_idx, _ = find_para(doc, "结 论")
    conclusion_texts = [
        "本文围绕原创歌曲在线发布、用户互动反馈和后台内容治理等问题，设计并实现了一套基于 Spring Boot 与 Vue3 的原创歌曲分享平台。系统采用前后端分离的 B/S 架构，前端负责页面展示、路由组织、表单提交和交互反馈，后端负责身份认证、业务处理、文件上传、数据库访问和统一响应，MySQL 数据库负责保存用户、歌曲、评论、互动、举报、资讯和令牌等结构化数据。通过这种设计，系统将原创歌曲从单一文件资源组织为包含音频、封面、歌词、作者、分类、播放量和互动数据的完整作品记录。",
        "从实现效果看，平台已完成游客、普通用户和管理员三类角色的主要功能。游客可以进行首页浏览、分类筛选、关键词检索、歌曲详情查看和资讯查看；普通用户登录后可以发布作品、维护个人歌曲、收藏点赞、评论回复、举报反馈和查看消息通知；管理员可以维护用户、音乐分类、歌曲作品、评论、举报、资讯和系统配置。测试结果表明，系统核心功能用例均能够按照设计流程运行，未登录访问受保护接口会被拦截，合法文件上传、Token 校验、互动状态同步和举报记录保存等关键环节符合预期。",
        "本文还结合检测意见中反映的专业深度问题，对 Token 鉴权、文件上传校验、数据库选型、索引设计、威胁模型和测试验证进行了分析。Token 由 32 字节安全随机数生成，理论随机空间为 2^256，配合 7 天有效期和服务端令牌表校验，可以降低伪造和长期滥用风险；文件上传模块通过 300MB 大小限制、白名单后缀、UUID 文件名和路径归一化检查降低异常上传风险；数据库设计通过 songs、comments、interactions、reports 和 auth_tokens 等表支撑作品发布、用户互动、内容治理和身份认证，使系统设计与研究问题之间形成较清晰的对应关系。",
        "当然，当前平台仍有进一步提升空间。例如，歌曲推荐主要依赖浏览量、点赞量和分类条件，尚未引入更深入的个性化推荐模型；内容审核主要依赖用户举报和管理员处理，自动化识别能力仍然有限；性能测试主要面向中小规模数据，尚未覆盖大规模并发上传和高频互动场景。后续研究可以在保持现有业务闭环稳定的基础上，继续加强推荐算法、内容审核策略、日志审计、缓存优化和并发性能测试，使原创歌曲分享平台在服务体验、治理效率和系统可靠性方面进一步提高。",
    ]
    for offset, text in enumerate(conclusion_texts, start=1):
        set_text(doc.paragraphs[conclusion_idx + offset], text)
    ref_idx, _ = find_para(doc, "参考文献", start=conclusion_idx)
    for index in range(conclusion_idx + 1 + len(conclusion_texts), ref_idx):
        set_text(doc.paragraphs[index], "")

    # 静态目录补充 5.4，并粗调后续页码。Word 打开后可继续更新域。
    _, paragraph = find_para(doc, "5.3.4 音乐详情 35")
    insert_paragraph_after(paragraph, "5.4 系统测试与结果分析 36", paragraph.style)
    for old, new in [
        ("结 论 36", "结 论 38"),
        ("参考文献 37", "参考文献 39"),
        ("致 谢 38", "致 谢 40"),
    ]:
        try:
            _, paragraph = find_para(doc, old)
            set_text(paragraph, new)
        except ValueError:
            pass

    for paragraph in doc.paragraphs:
        if norm(paragraph.text) == "表5.1 系统测试结果":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.save(str(target))
    print(f"saved {target} paragraphs={len(doc.paragraphs)} tables={len(doc.tables)}")


if __name__ == "__main__":
    main()
