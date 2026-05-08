from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor


WORK = Path(r"E:\javaCode\springbooton398\thesis_assets\review_work")
SRC = WORK / "review_marked_base.docx"
OUT = WORK / "review_marked_with_rewrites.docx"

RED = RGBColor(192, 0, 0)
BLUE = RGBColor(31, 78, 121)


def set_font(run, font_name="宋体", size=10.5, color=RED, bold=False):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.bold = bold


doc = Document(str(SRC))
base_paragraphs = list(doc.paragraphs)
styles = doc.styles

if "Rewrite Red Reference" not in styles:
    style = styles.add_style("Rewrite Red Reference", WD_STYLE_TYPE.PARAGRAPH)
    style.font.name = "宋体"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    style.font.size = Pt(10.5)
    style.font.color.rgb = RED
    style.paragraph_format.space_before = Pt(2)
    style.paragraph_format.space_after = Pt(4)


def insert_after(paragraph, text, label="【修改后参考】"):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    p = paragraph._parent.add_paragraph()
    p._p = new_p
    p._element = new_p
    p.style = "Rewrite Red Reference"
    r1 = p.add_run(label)
    set_font(r1, bold=True)
    r2 = p.add_run(text)
    set_font(r2)
    return p


def insert_after_original_index(idx_1based, text, label="【修改后参考】"):
    return insert_after(base_paragraphs[idx_1based - 1], text, label)


rewrites = {
    21: (
        "本文围绕原创歌曲在线发布、浏览互动和后台维护等需求，构建了一个基于 Vue3 与 Spring Boot 的原创歌曲分享平台。"
        "系统面向游客、普通用户和管理员三类角色，普通用户可在创作者中心发布作品、管理个人歌曲、参与收藏点赞、评论回复、举报反馈和消息通知查看，管理员可对用户、分类、作品、评论、举报和资讯等内容进行维护。"
        "平台采用 MySQL 保存核心业务数据，并通过 Token 鉴权和文件上传功能支撑用户登录、权限控制以及封面、音频、歌词等资源管理。"
    ),
    22: (
        "系统实现后，已形成游客浏览、用户创作互动和管理员后台维护的基本业务闭环。"
        "游客可以浏览首页、歌单、歌手和歌曲详情；普通用户可以完成作品发布、互动反馈和个人中心管理；管理员可以完成平台基础数据和内容信息维护。"
        "运行结果表明，该系统能够满足原创歌曲分享平台的基本使用需求。"
    ),
    88: (
        "随着数字音乐平台和在线内容社区的发展，原创音乐作品的传播逐渐从单一展示转向发布、互动、反馈和治理并重的模式。"
        "创作者不仅需要上传音频文件，还需要管理封面、歌词、分类、发布时间等作品信息；用户也不再只是被动收听，而是通过收藏、点赞、评论、回复和举报等方式参与作品传播。"
        "因此，建设面向原创歌曲发布与互动管理的 Web 平台，具有较明确的应用价值。"
    ),
    103: (
        "结合当前原创歌曲分享平台的发展现状可以看出，平台建设不仅要解决歌曲浏览和播放问题，还需要关注创作者作品管理、用户互动反馈和后台内容治理。"
        "本项目通过创作者中心实现个人作品发布与管理，通过评论回复、收藏点赞和举报功能增强用户互动，通过后台管理和消息通知提升平台维护效率，从而回应当前平台建设中互动不足和治理不集中等问题。"
    ),
    198: (
        "本项目后端使用 Java 与 Spring Boot 实现接口服务，主要承担登录鉴权、歌曲数据查询、作品发布、评论回复、举报处理、文件上传和消息通知查询等业务逻辑。"
        "后端通过统一返回对象封装处理结果，并结合拦截器校验 Token，使普通用户和管理员能够在各自权限范围内访问对应接口。"
    ),
    204: (
        "在数据访问方面，项目主要使用 Spring JDBC 中的 JdbcTemplate 和 SimpleJdbcInsert 完成数据库操作。"
        "服务端根据不同业务接口执行分页查询、条件筛选、新增、修改和删除等操作，并通过模块配置减少重复 CRUD 代码，使数据访问逻辑更加统一。"
    ),
    226: (
        "标题可调整为“创作者中心作品发布与管理代码”。展示时建议保留 loadMySongs() 和 submitPublish() 两个方法：前者用于加载当前用户发布的作品列表，后者根据 editingSongId 判断执行新增作品或修改作品，并在提交成功后重新加载作品数据。"
    ),
    264: (
        "标题可调整为“消息通知后端查询代码”。该接口根据当前登录用户编号查询作品被举报、作品被点赞等通知数据，并按照 addtime 倒序封装为通知列表，返回给前端消息通知弹窗展示。"
    ),
    365: (
        "标题可调整为“管理员账号新增核心接口代码”。管理员账号新增页面提交时请求 /admins/save，后端通过通用 save 接口完成权限校验，并调用 legacyCrudService.save() 将账号信息写入 admins 表。"
    ),
    376: (
        "游客模块面向未登录访问者，主要提供首页推荐、歌单浏览、歌手浏览和音乐详情查看等功能。游客可以在不登录的情况下了解平台作品内容，当需要发布作品、收藏点赞、发表评论或进入个人中心时，再通过登录或注册入口转为普通用户。"
    ),
    411: (
        "本文围绕原创歌曲分享平台的建设与实现展开，完成了游客浏览、普通用户创作互动和管理员后台维护三类角色的主要功能。"
        "系统以原创歌曲作品为核心，结合分类浏览、作品发布、评论回复、收藏点赞、举报反馈和消息通知等功能，初步实现了原创音乐作品从发布到互动再到管理的业务流程。"
    ),
    412: (
        "从功能应用看，原创歌曲分享平台能够为创作者提供作品发布和个人作品管理入口，为普通用户提供歌曲浏览、收藏点赞、评论交流和举报反馈渠道，也为管理员提供用户、分类、作品、评论、举报和资讯等后台维护功能。"
        "这些功能共同支撑了原创歌曲资源的展示、传播和管理。"
    ),
    413: (
        "通过分析可以看出，当前原创歌曲分享平台建设仍存在原创作品推广渠道有限、用户互动深度不足、内容审核机制有待完善、个性化服务水平不高等共性问题。"
        "因此，后续平台建设可从内容质量、用户服务、平台治理和智能推荐等方面继续优化。"
    ),
    414: (
        "今后，原创歌曲分享平台的发展应更加重视原创作品传播、用户体验提升和平台内容治理。"
        "通过完善互动反馈机制、加强内容审核管理，并结合个性化推荐等技术手段，可以进一步提升平台的服务效果和应用价值。"
    ),
    415: (
        "参考文献建议重新调整为三类：一类为数字音乐平台、原创音乐传播、在线社区或用户生成内容相关研究；一类为 Spring Boot、Vue3、前后端分离和 Web 系统开发相关资料；一类为 MySQL、Token 鉴权、文件上传或 Web 安全相关资料。"
        "校园信息系统方向文献可少量保留作为信息系统建设参考，但不宜占主要比例。"
    ),
}

for idx, text in rewrites.items():
    insert_after_original_index(idx, text)

doc.save(str(OUT))
print(str(OUT))
