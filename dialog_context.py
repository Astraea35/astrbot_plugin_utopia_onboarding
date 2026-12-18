from __future__ import annotations

import re

# These are conversational cues, never facts about another player's device.
HELPER_ADVICE = re.compile(
    r"^(?:你|您)(?:先|再|可以|直接|试着).{0,16}(?:启动器|整合包|导入|重装|补丁)|"
    r"^(?:注册(?:得|要)先?进多人游戏|正版(?:不需要|不用)打补丁吧|"
    r"你下(?:的)?群里(?:的)?包吗|好[，, ]*我试试)[。！!？? ]*$|"
    r"^(?:你|您)(?:上次|之前|自己|的).{0,16}密码|"
    r"^(?:你|您).{0,12}(?:退出|重新登录|再输入|输入.{0,8}试|试一下|试试|空格)|"
    r"^(?:退出去?|重启|重新登录|换个地址|换条线路).{0,18}(?:再|试|输入)|"
    r"^(?:是不是|有没有一种可能).{0,12}(?:空格|密码|服务器地址)"
)
RESUME_HELP = re.compile(
    r"(?:继续|重新|再)(?:帮我|帮忙|协助|排查)|(?:现在|回来|回来了).{0,5}继续|"
    r"(?:我又|我想继续).{0,8}(?:进服|玩这个服|玩服务器)"
)
VAGUE_IMAGE_QUESTION = re.compile(
    r"^(?:这|这个|这步|它|那|那个).{0,5}(?:怎么|咋|如何|要|需要|啥|什么)|"
    r"^(?:怎么|咋|如何).{0,5}(?:弄|农|整|办|处理)[?？。!！]*$"
)
FOLLOW_UP = re.compile(
    r"还是|没用|无效|仍然|依旧|什么原因|啥原因|什么情况|怎么回事|咋回事|有没有办法|有办法吗|"
    r"然后|接下来|这一步|这样|这个|那个|哪里|怎么|咋|不行|不懂|不会|找不到|没有|不对|失败|"
    r"报错|过期|黑屏|闪退|卡住|卡在|卡吗|卡不卡|啥意思|手机|电脑|安卓|苹果|启动|安装|解压|"
    r"验证码|绑定|注册|登录|打不开|进不去|连不上|忘记|密码|新号|数据|领地|存档|移过来|"
    r"下啥|下载哪个|哪个包|哪个整合包|^是.{0,12}(这|那|启动|登录|验证|多人)"
)
IMAGE_DOWNLOAD_QUESTION = re.compile(
    r"^(?:下啥|下载哪个|下哪个|哪个包|哪个整合包|这个下哪个|这个怎么下|这下哪个)[?？。！! ]*$",
    re.I,
)
IMAGE_CHOICE = re.compile(r"^(?:哪一?个|第[一二三123]个|这一个|这个|这个是什么)[吗呢啊嘛]?[?？。！! ]*$")
RETRY = re.compile(
    r"^(?:我|这|这个|那|但是|可)?(?:还是|仍然|依旧|都|也|又)?"
    r"(?:没(?:有)?用|无效|不行|不显示|不见了|这样|没变化|不对|没解决|报刚才那个错|"
    r"(?:是)?(?:什么|啥)原因|有没有办法|有办法吗|怎么办|咋办|怎么回事|"
    r"(?:重新|又)?(?:重启|重装|装|试|试过|试了|重启了|重装了)(?:了)?[一二三四五六七八九十好几\d]+[次遍]了?)"
    r"[了啊呀呢嘛吗吧。！？!?~～ ]*$"
)
PROBLEM_DETAIL = re.compile(
    r"^(?:后面|然后|打补丁|禁用|我删了|提示.{0,18}(?:不兼容|不匹配|错误)|"
    r"(?:我)?(?:刚|已经|又|重新)?(?:装|安装|重装|重启|试)了(?:一遍|一次)?)[。！？!? ]*$"
)
SUPPLEMENT = re.compile(
    r"(?m)^\[(消息自带内容补充|引用目标|引用消息正文|引用消息自带内容补充|语音转写（已成功识别）)\]\r?\n"
)


def player_text(text: str) -> str:
    """Keep the author's words, not attachment URLs or copied reply bodies."""
    parts = SUPPLEMENT.split(text)
    body = parts[0].strip()
    for label, content in zip(parts[1::2], parts[2::2]):
        if label.startswith("语音转写") and content.strip() not in body:
            body = (body + "\n" + content.strip()).strip()
    return body


def display_issue(text: str) -> str:
    if re.search(r"^(?:你|您|他|她)|别人|听说|他说|帮他|已经解决|好看|穿模|盔甲", text):
        return ""
    if (re.search(r"鼠标|光标", text) and "全屏" in text
            and re.search(r"不见|消失|不显示|看不见|看不到|没有鼠标", text)):
        return "cursor"
    if re.search(
        r"(?:我|自己)(?:的)?皮肤.{0,8}(?:不显示|没显示|看不到|不见|显示不出来)|"
        r"(?:显示的?不是|看不到|不显示|怎么.{0,6}显示)(?:我)?自己(?:的)?皮肤", text
    ):
        return "skin"
    return ""


COBBLEMON_LINK = "https://mhwtb.shop/guide-cobblemon-start.html#download"
COBBLEMON_PACK = (
    "方可梦用群文件「安装包」里文件名带“方可梦”的最新版，按包内说明解压或导入，"
    "选 Lets go cobblemon master 实例。两个服的模组别混装。\n" + COBBLEMON_LINK
)
UTOPIA_PACK = (
    "乌托邦选官网快速开始页标明的最新完整包，别按列表顺序选。"
    "电脑端的 .7z 完整包先解压，再用启动器导入里面的 modpack.mrpack。\n"
    "https://mhwtb.shop/guide-start.html#before-install"
)
WORLD_QUESTION = "下载入口在群文件。你要玩乌托邦还是方可梦？两个服的整合包不同，按文件名选，别按排列顺序选。"
PACK_REQUEST = re.compile(
    r"(?:下(?:载)?|安装)(?:的是|的|要|了)?(?:哪一?个|啥|什么包)|"
    r"(?:整合包|客户端).{0,4}(?:选|用)哪一?个|哪一?个(?:整合)?包|"
    r"(?:整合包|客户端).{0,6}(?:在哪|哪里|怎么下|怎么装)|(?:方可梦|乌托邦).{0,5}(?:怎么装|怎么下)"
)
COBBLEMON = re.compile(r"方可梦|cobblemon", re.I)


def requested_world(text: str) -> str:
    """An explicit destination outweighs a mention of a different installation."""
    match = re.search(r"(?:我想玩|我要玩|我玩|想进|要进|打算玩|换到|改玩|想玩)(乌托邦|方可梦|cobblemon)", text, re.I)
    if match:
        text = match[1]
    elif re.search(r"不(?:是|想|要)?玩|不是|别下|不用", text):
        return ""
    cobblemon = bool(COBBLEMON.search(text))
    if cobblemon == ("乌托邦" in text):
        return ""
    return "cobblemon" if cobblemon else "utopia"


def pack_reply(facts: dict) -> str:
    if facts.get("world") == "cobblemon":
        return COBBLEMON_PACK
    if facts.get("world") == "utopia":
        if facts.get("device") == "电脑":
            return UTOPIA_PACK
        return "选乌托邦官网快速开始页标明的最新完整包，别按排序选。" + (
            "你用电脑还是安卓手机？" if not facts.get("device") else ""
        ) + "\nhttps://mhwtb.shop/guide-start.html"
    return WORLD_QUESTION


ADDRESS_QUESTION = re.compile(
    r"(?:地址|线路).{0,5}(?:多少|哪|几|换|[?？])|"
    r"^[一二三四五六123456](?:是|的)?(?:多少|哪个|在哪|呢)[?？。]*$|"
    r"^我只有[一二三四五六123456][。！!]*$"
)
OUTSIDE_ONBOARDING = re.compile(
    r"(?:文件|模组|mod|插件|数据包).{0,24}(?:转换|转成|移植|适配|定制|开发)|"
    r"(?:转换|转成|移植|适配|定制|开发).{0,24}(?:服务器版本|服务端|模组|mod|插件)|"
    r"(?:光影|材质|资源包).{0,24}(?:月亮|太阳|天空|颜色|画面|好看|效果|显示|问题)|"
    r"(?:月亮|太阳|天空).{0,16}(?:光影|材质)|"
    r"地址卡|(?:画|制作|生成|设计).{0,12}(?:地址图|宣传图|海报)",
    re.I,
)
ENTRY_FAILURE = re.compile(
    r"进不去|进不来|连不上|无法连接|连接失败|未绑定|验证码.{0,8}过期|"
    r"(?:游戏|客户端|启动器).{0,8}(?:闪退|崩溃|黑屏|启动不了|打不开)|"
    r"(?:安装|下载|解压).{0,8}(?:失败|报错|错误|不了|损坏)|"
    r"注册表.{0,12}(?:失败|不匹配)|(?:实体|注册项|条目).{0,12}(?:无法识别|缺失)",
    re.I,
)

MAID_MOD = r"(?:车[万萬]女仆|touhou_little_maid|touhou little maid(?:: orihime)?)"
MAID_MISSING = re.compile(
    rf"(?:(?:(?P<self>我(?:这边|的客户端)?(?:确实|才发现)?)[，, ]*"
    rf"|(?P<error>(?:游戏|客户端|报错)?提示)[：: ]*)?"
    rf"(?:没(?:有)?装|缺(?:少|失)?|找不到)[：: ]*(?:模组[：: ]*)?{MAID_MOD}"
    rf"|(?P<english>missing(?: required)? mod[：: ]+{MAID_MOD}|mod[：: ]+{MAID_MOD} is missing))"
    r"(?:[ ]*(?:模组|mod))?(?:了|啊|呀)?[。！! ]*",
    re.I,
)
MAID_MOD_GUIDE = (
    "只缺车万女仆（touhou_little_maid）的话，先退游戏，去群文件下咱服的 Fabric 版\n"
    "把 .jar 放进你现在玩的乌托邦实例的 mods 文件夹，重启游戏\n"
    "找不到或者还缺别的，就去群文件的「安装」里下最新的完整整合包\n"
    "弄完还报缺失或版本不对，把完整报错截图发给管理组看看\n"
    "https://mhwtb.shop/guide-start.html#download-qq"
)


def reports_missing_maid(text: str, active: bool) -> bool:
    """Allow a terse missing-mod update in the same player's help conversation."""
    match = MAID_MISSING.fullmatch(text.strip())
    return bool(match and (active or match["self"] or match["error"] or match["english"]))


def is_outside_onboarding(text: str) -> bool:
    """Exclude development and cosmetic chat while retaining explicit entry failures."""
    return bool(OUTSIDE_ONBOARDING.search(text) and not ENTRY_FAILURE.search(text))


def update_facts(previous: dict, messages: list[str]) -> dict:
    """Remember only device and progress explicitly stated by this player.

    Args:
        previous: Facts retained from this player's last answered request.
        messages: Chronological messages belonging to this player only.

    Returns:
        A bounded factual summary without credentials or other users' details.
    """
    facts = {k: previous.get(k, "") for k in ("device", "stage", "world")}
    tried = list(previous.get("tried", []))[-4:]
    for text in messages:
        world = requested_world(text)
        if world and world != facts["world"]:
            if facts["world"]:
                facts["stage"] = ""
                tried.clear()
            facts["world"] = world
        if re.search(r"电脑|windows|\bpc\b|pcl", text, re.I) and not re.search(
            r"不是电脑|非电脑|不用电脑", text
        ):
            facts["device"] = "电脑"
        elif re.search(r"安卓|手机|fcl", text, re.I) and not re.search(
            r"不是手机|非安卓", text
        ):
            facts["device"] = "安卓手机" if "苹果" not in text else "苹果设备"
        symptom = display_issue(text)
        if re.search(r"进不去|进不来|连不上|连接失败", text) and facts["stage"] in {"skin", "cursor"}:
            facts["stage"] = "connection"
        elif symptom:
            facts["stage"] = symptom
        elif PACK_REQUEST.search(text):
            facts["stage"] = "download"
        elif re.search(
            r"注册表|实体.*无法识别|unknown to this client|registry.?sync", text, re.I
        ):
            facts["stage"] = "connection"
        elif re.search(r"官网|网站|网页", text):
            facts["stage"] = "website"
        elif re.search(r"数据|存档|领地|新号", text):
            facts["stage"] = "account_data"
        elif re.search(r"验证码|绑定|未绑定", text):
            facts["stage"] = "binding"
        elif re.search(r"密码|注册|登录|登陆|/login", text, re.I):
            facts["stage"] = "login"
        elif re.search(r"地址|线路", text) or ADDRESS_QUESTION.search(text):
            facts["stage"] = "address"
        elif re.search(r"解压|crc|压缩包|损坏", text, re.I):
            if facts["stage"] != "connection":
                facts["stage"] = "extract"
        elif re.search(
            r"下载|整合包|群文件|模组怎么装|本服的包|包从哪|包在哪|包咋|这个包|mod",
            text,
            re.I,
        ):
            if facts["stage"] != "connection":
                facts["stage"] = "download"
        elif re.search(r"启动|闪退|黑屏|加载", text):
            facts["stage"] = "launch"
        elif re.search(r"进不去|进不来|连不上|连接|卡吗|卡不卡|玩不了", text):
            # An unspecific complaint does not undo an already known failing step.
            facts["stage"] = facts["stage"] or "connection"
        if RETRY.fullmatch(text) or re.search(r"试过|都试|还是|不行|失败|错误|报错|不对|损坏|重装了|重新装了", text):
            if text and text not in tried:
                tried.append(text[:120])
    facts["tried"] = tried[-4:]
    return facts


def stage_fallback(facts: dict, text: str) -> str:
    """Ask a useful, stage-specific question when all model attempts fail.

    Args:
        facts: Explicit same-player device and progress facts.
        text: Latest text, used only to identify a CRC error.

    Returns:
        A conservative next step without inventing server operations or addresses.
    """
    stage = facts.get("stage")
    device = facts.get("device")
    link = "\nhttps://mhwtb.shop/guide-start.html"
    if stage == "cursor":
        if re.search(r"重启|重装", text):
            return "不用再重启了。先用窗口模式，记下游戏版本、是否开了游戏覆盖层，以及全屏菜单里有没有指针，方便管理组复现。"
        if re.search(r"原因|回事", text):
            return "仅凭全屏看不到指针还不能确定原因。可以对比主菜单和进服后的 Esc 菜单，看看是不是只有进服后才出现。"
        if "办法" in text:
            return "可以先退出全屏，把窗口最大化继续玩。如果开了录屏或游戏覆盖层，临时关掉再切回全屏对比一次。"
        if RETRY.fullmatch(text) or facts.get("tried"):
            return "先用能看到鼠标的窗口模式。全屏按 Esc 后菜单里的指针也看不见吗？说下游戏版本和已经试过的操作。"
        return "全屏时按 Esc 打开菜单看看：是菜单里也没有鼠标，还是只有操作角色时看不到指针？走动时通常只显示准星。"
    if stage == "skin":
        if re.search(r"原因|回事", text):
            return "如果只有自己看到的皮肤不对，先核对本地模型设置；如果其他玩家看到的也不对，再核对启动器选中的账号。"
        if RETRY.fullmatch(text) or facts.get("tried"):
            return "先别再删模组了。其他玩家看到的也是错误皮肤吗？发一下当前角色和模型选择界面的截图，遮住账号信息。"
        return "先确认你想显示的是账号皮肤还是 YSM 模型。切回默认人物模型后，按 F5 看看自己的皮肤是否恢复。"
    if facts.get("world") == "cobblemon":
        if stage == "download":
            return COBBLEMON_PACK
        return "方可梦现在卡在启动器、加载界面还是连接服务器？有报错的话发完整提示，先别换其他服的包。\n" + COBBLEMON_LINK
    if stage == "website":
        return (
            "浏览器上提示啥？要下包的话群文件和群公告也能看"
            + link
        )
    if stage == "address":
        return "地址跟这页对一下，临时线路看管理组公告\nhttps://mhwtb.shop/utopia.html#connect"
    if stage == "extract" and device == "电脑":
        if re.search(r"crc|损坏|校验", text, re.I):
            return (
                "CRC 校验报错的话，这个包先别用了\n报错截全留一下，看看包下完整没，重新下个试试"
                + link
            )
        return "解压的时候提示啥？报错截全点发下" + link
    if stage in {"download", "extract", "launch"}:
        if not device:
            return "你用电脑还是安卓手机" + link
        return "卡在哪一步了？有报错就把完整提示发下" + link
    if stage == "login":
        return (
            "先别重新注册，登录的时候提示啥？\n密码只在游戏里输，别发群里"
            + link
        )
    if stage == "binding":
        return (
            "绑定失败提示啥？验证码用你自己游戏里现在显示的那个，密码别发群里"
            + link
        )
    if stage == "connection":
        return "是启动游戏时就失败，还是点加入服务器后断开？把完整报错发一下，记得遮住账号和验证码。" + link
    return "卡在哪了？有报错的话把提示截全发下" + link
