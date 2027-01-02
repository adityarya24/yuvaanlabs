#!/usr/bin/env python3
"""Build hivelane/zh/index.html from the English page.

Run it after every change to hivelane/index.html. It stops when an English
text it knows is gone or when visible English sentences are left over, so the
two pages can't drift apart quietly.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "hivelane/index.html").read_text()

T = [
 # head
 ('<html lang="en">', '<html lang="zh-CN">'),
 ('Hivelane: make Claude Code, Codex and OpenCode work as one team', 'Hivelane：让 Claude Code、Codex、OpenCode 像一个团队一样工作'),
 ('Your coding agents plan together, review each other and take over at usage limits. One control room, one shared memory. Windows, Linux, macOS. 7-day trial, no card.', '让编程 Agent 一起讨论方案、写代码、互相审查，不用你来回复制粘贴。额度用完时自动接手，一个控制台，共享记忆。支持 Windows、Linux、macOS，免费试用 7 天，无需绑卡。'),
 ('Hivelane: make your coding agents work as one team. 7-day trial, no card.', 'Hivelane：让你的编程 Agent 像一个团队一样工作。免费试用 7 天，无需绑卡。'),
 ('Makes your coding agents work as one team: they discuss a plan, write, review each other, hand work on at usage limits and share one memory, from a control room on your machine.', '让编程 Agent 像一个团队一样工作：讨论方案、写代码、互相审查，额度用完时交接，共享同一份记忆，都在你电脑上的控制台里完成。'),
 # nav, hero
 ('aria-label="Main"', 'aria-label="主导航"'),
 ('>How it works</a>', '>工作方式</a>'), ('>Pricing</a>', '>价格</a>'), ('>Install</a>', '>安装</a>'), ('>Download</a>', '>下载</a>'),
 ('<h1>Make your coding agents work as one team.</h1>', '<h1>让你的编程 Agent <span>像一个团队</span><span>一样工作</span></h1>'),
 ("Claude Code, Codex and the others plan together, review each other's code and take over when one hits its limit. You give the task and decide what lands.", 'Claude Code、Codex 和其他 Agent 一起讨论方案、互相审查代码，一个额度用完，另一个接着做。你只管布置任务，并决定哪些改动留下。'),
 ('>Start the 7-day trial</a>', '>免费试用 7 天</a>'), ('>See one task, start to finish</a>', '>看一个任务从头到尾怎么完成</a>'),
 ('No card needed. $29 once if you keep it.', '无需绑卡。想继续用，一次付 $29。'),
 ("Hivelane's control room: three jobs running, one waiting for you, and how much each agent has left before its limit", 'Hivelane 控制台：三个任务在运行，一个在等你，以及每个 Agent 剩余的额度'),
 ('The control room, version 1.4. Every screen on this page is the real app with an example project.', '1.4 版控制台。本页截图都来自真实软件，项目是示例。软件界面目前是英文。'),
 ('>Works with</li>', '>支持</li>'),
 # one task
 ('One task, start to finish.', '一个任务，从头到尾'),
 ('A payment webhook sometimes charges a customer twice. Here is how the team gets it fixed.', '支付 webhook 偶尔会向客户重复扣款。看看这个团队怎么修好它。'),
 ('Say what you need', '说出你要什么'),
 ('Type the task, or press Speak and say it in one of twelve languages. Your voice is turned into text on your own computer.', '打字，或者按 Speak 直接说，支持十二种语言。语音在你自己的电脑上转成文字。'),
 ('Hivelane picks the agent that fits, or you pick one yourself.', 'Hivelane 会挑选合适的 Agent，你也可以自己指定。'),
 ('New job form with the task typed in, a Speak button, and Change code, with review selected', '新任务表单：已填写任务，有 Speak 按钮，并选择了带审查的代码修改'),
 ('Let them argue before anyone writes code', '先让它们争论，再动手写代码'),
 ("Each agent reads your code and answers alone. Then they pick holes in each other's plans. You watch it as a group chat and can step in, like here: no new services.", '每个 Agent 先读你的代码，各自独立回答，然后互相挑方案里的毛病。你像看群聊一样看着，也可以随时插话，比如这里：不要引入新服务。'),
 ('One of them writes the final plan.', '最后由其中一个写出定稿方案。'),
 ('Group chat: Codex, Claude Code and Antigravity each propose a plan, the human says no new services, and all three choose plan A', '群聊：Codex、Claude Code 和 Antigravity 各提一个方案，用户说不要新服务，三个都选了方案 A'),
 ('One writes, another reviews', '一个写，另一个审查'),
 ("Your tests run, a different agent reads the change, and what it finds goes straight back to the writer. You don't carry messages between terminals.", '先跑你的测试，再由另一个 Agent 阅读改动，发现的问题直接退回给写代码的那个。你不用在终端之间传话。'),
 ('An approval never overrides a failing test.', '测试没通过，审查通过也没用。'),
 ('Job page: npm test passed, Codex wrote, Claude Code asked for changes in round one and approved in round two', '任务页面：npm test 通过，Codex 写代码，Claude Code 第一轮要求修改，第二轮通过'),
 ('Bring it in with one button', '一键放进你的项目'),
 ('The change waits on its own branch. One press puts it into your project, uncommitted, like your own edits. Another press takes it out again.', '改动先留在单独的分支上。按一下就放进你的项目，不会提交，和你自己改的一样。再按一下就能撤出来。'),
 ('Ready to bring in: the button Bring into my project', '可以放入项目：Bring into my project 按钮'),
 ('The change: each payment event is stored by its id before charging', '改动内容：扣款前先按 id 保存每个支付事件'),
 # team, limits, memory
 ('You choose who does what.', '谁做什么，由你决定'),
 ('Who leads, who codes, who reviews and who stands in, each with its own model and effort. Set one default team, and a different one for any project.', '谁带队、谁写代码、谁审查、谁替补，每个都能单独选模型和思考强度。设一个默认团队，任何项目也可以有自己的团队。'),
 ('Team page: Claude Code leads and reviews, Codex writes code, OpenCode is the backup', '团队页面：Claude Code 带队并审查，Codex 写代码，OpenCode 替补'),
 ('One hits its limit. The work goes on.', '额度用完，<br>工作继续'),
 ('Hivelane shows how much each agent has left. In a live Claude Code or Codex session you get a warning and choose who takes over. Background jobs can move to the next agent on their own.', 'Hivelane 显示每个 Agent 还剩多少额度。在 Claude Code 或 Codex 的实时会话里，你会收到提醒，并选择由谁接手。后台任务可以自动交给下一个 Agent。'),
 ('The next one starts from the goal, the changes so far and the last checkpoint.', '接手的 Agent 从目标、已有改动和最近的检查点继续。'),
 ('Agents with their remaining usage: Claude Code is down to 9 percent, Codex has 71 percent free', '各 Agent 的剩余额度：Claude Code 只剩 9%，Codex 还有 71%'),
 ('Explain your project once.', '项目只需讲一遍'),
 ('One memory for every agent and every session. What Codex learned today, Claude Code knows tomorrow, including why you decided it.', '所有 Agent、所有会话共用一份记忆。Codex 今天知道的，Claude Code 明天也知道，包括当初为什么这么决定。'),
 ('Write your rules once too. Every agent gets them with every job. It all lives in a database on your machine, and you can delete any fact.', '规则也只写一次，每个任务都会带给每个 Agent。这些都存在你电脑上的数据库里，任何一条都可以删除。'),
 ('Project memory: three facts the agents saved, each with a Forget button', '项目记忆：Agent 保存的三条事实，每条都有 Forget 按钮'),
 ('Project rules: no new services without asking me, do not touch the migrations folder, every fix comes with a test', '项目规则：引入新服务前先问我，不要动 migrations 文件夹，每个修复都要带测试'),
 # control room
 ('Every project in one place.', '所有项目，一处管理'),
 ('Run <code>hivelane dashboard</code> and the control room opens in your browser. The page is served on your machine only, light or dark like the rest of your system.', '运行 <code>hivelane dashboard</code>，控制台就会在浏览器里打开。页面只在你的电脑上运行，深色或浅色跟随系统。'),
 ('<dt>Jobs</dt><dd>Start, stop and run again. See the result, the checks and the change.</dd>', '<dt>任务</dt><dd>启动、停止、重跑，查看结果、测试和改动。</dd>'),
 ('<dt>Chats</dt><dd>All discussions between your agents, and the ones waiting for you.</dd>', '<dt>讨论</dt><dd>Agent 之间的所有讨论，以及在等你回复的那些。</dd>'),
 ('<dt>Tokens</dt><dd>What each job used, and each agent per project.</dd>', '<dt>Token</dt><dd>每个任务用了多少，每个项目里各个 Agent 用了多少。</dd>'),
 ('<dt>Team and rules</dt><dd>A default for everything, and your own for each project.</dd>', '<dt>团队和规则</dt><dd>团队有一套默认设置，每个项目也可以有自己的团队和规则。</dd>'),
 ("A project page in dark mode with a new job form and the project's jobs", '深色模式的项目页面，包含新任务表单和该项目的任务'),
 # terminal
 ('Rather stay in the terminal?', '更喜欢用终端？'),
 ('It works there too. Or ask for it in plain words from Claude Code or Codex.', '终端里也能用。也可以在 Claude Code 或 Codex 里直接用日常语言提出来。'),
 ('Open the lead of this project', '打开本项目的带队 Agent'), ('Give a job to the agent that fits', '把任务交给合适的 Agent'), ('Let agents discuss a question', '让 Agent 讨论一个问题'), ('Write, test and review', '写代码、测试、审查'), ('Carry on where an agent stopped', '从 Agent 停下的地方继续'),
 ("<b>Out of each other's way.</b> A code change from the control room runs in its own git worktree, and Hivelane flags it when two agents head for the same files.", '<b>互不干扰。</b>从控制台发起的代码修改在单独的 git worktree 里进行，两个 Agent 要改同一批文件时，Hivelane 会提醒。'),
 ("<b>Laptop and server together.</b> Queue a job on your server and let your laptop's agents do it. Memory syncs over your own SSH connection.", '<b>笔记本和服务器一起用。</b>在服务器上排任务，让笔记本上的 Agent 来做。记忆通过你自己的 SSH 连接同步。'),
 ('<b>Pull requests, if you want them.</b> Finished work can be opened as a PR. Not when checks fail, and not when the diff looks like it holds a secret.', '<b>需要时可以开 PR。</b>完成的工作可以开成 PR。检查没通过，或者 diff 里像是有密钥时，不会发布。'),
 ('<b>It asks instead of guessing.</b> When a task needs your call, the agent records the options and waits, even across a restart.', '<b>不确定就问你。</b>需要你拍板时，Agent 会记下选项并等待，重启后也不会丢。'),
 # pricing
 ('Try it for a week. Pay once.', '先试一周，只付一次钱'),
 ('>Trial</div>', '>试用</div>'), ('<small>for 7 days</small>', '<small>7 天</small>'), ('<p>The full product. No card.</p>', '<p>完整版，无需绑卡。</p>'),
 ('<li>Everything in Hivelane</li>', '<li>Hivelane 的全部功能</li>'), ('Your key comes by email and works on 2 machines', '密钥通过邮件发送，可在 2 台电脑上使用'), ('When it ends, your agents keep working as before', '试用结束后，你的 Agent 照常工作'),
 ('Where should we send the key?', '密钥发到哪个邮箱？'), ('>Email me a key</button>', '>把密钥发给我</button>'), ('aria-hidden="true">Website <input', 'aria-hidden="true">网站 <input'),
 ('>Founders Edition</div>', '>创始版</div>'), ('<small>once</small>', '<small>一次付清</small>'), ('<p>For the first 100 buyers, then $49. No subscription.</p>', '<p>前 100 位买家的价格，之后 $49。不是订阅。</p>'),
 ('<li>Control room, with voice</li>', '<li>控制台，支持语音</li>'), ('<li>Discussions and the review loop</li>', '<li>讨论和互审循环</li>'), ('<li>Your own team for every project</li>', '<li>每个项目都有自己的团队</li>'), ('<li>Handoff at usage limits</li>', '<li>额度用完时交接</li>'), ('<li>Shared memory, synced across your machines</li>', '<li>共享记忆，可在你的多台电脑间同步</li>'), ('<li>One key for 2 machines</li>', '<li>一个密钥用于 2 台电脑</li>'),
 ('>Get it for $29</a>', '>$29 购买</a>'), ('Checkout by Dodo Payments. Your key arrives by email. <a href="refund/">14-day refund</a>.', '由 Dodo Payments 收款，密钥通过邮件发送。<a href="refund/">14 天内可退款</a>。'),
 # install
 ('One line to install.', '一行命令安装'),
 ('64-bit Windows, Linux (glibc 2.35 or newer, such as Ubuntu 22.04) or a Mac with Apple silicon. Nothing else to install.', '支持 64 位 Windows、Linux（glibc 2.35 或更新，例如 Ubuntu 22.04）和 Apple 芯片的 Mac。不需要安装其他东西。'),
 ('>Direct downloads</a>', '>直接下载</a>'), ('<b>Windows (PowerShell)</b>', '<b>Windows（PowerShell）</b>'), ('<b>macOS and Linux</b>', '<b>macOS 和 Linux</b>'), ('<b>Then, in a new terminal</b>', '<b>然后打开一个新终端</b>'), ('&lt;your key&gt;', '&lt;你的密钥&gt;'),
 ('aria-label="Copy the Windows command">Copy<', 'aria-label="复制 Windows 命令">复制<'), ('aria-label="Copy the macOS and Linux command">Copy<', 'aria-label="复制 macOS 和 Linux 命令">复制<'),
 ('The installer connects Hivelane to the agents it finds. Restart your agent sessions once so they load it. Run the same line again to update.', '安装程序会把 Hivelane 接到它找到的 Agent 上。请重启一次 Agent 会话来加载。再运行同一行命令就是更新。'),
 ("<b>Using Codex?</b> It only runs hooks you have trusted. Start <code>codex</code>, run <code>/hooks</code> and trust the Hivelane hooks. Otherwise Codex sessions don't get the limit warning.", '<b>在用 Codex？</b>它只运行你信任过的 hook。启动 <code>codex</code>，运行 <code>/hooks</code>，信任 Hivelane 的 hook，否则 Codex 会话收不到额度提醒。'),
 ('<b>Stuck?</b> Run <code>hivelane doctor</code>, or write to <a href="mailto:support@yuvaanlabs.com">support@yuvaanlabs.com</a>. I read every mail.', '<b>遇到问题？</b>运行 <code>hivelane doctor</code>，或写信到 <a href="mailto:support@yuvaanlabs.com">support@yuvaanlabs.com</a>（请用英文），每封邮件我都会看。'),
 # questions
 ('<h2>Questions</h2>', '<h2>常见问题</h2>'),
 ('What is Hivelane?', 'Hivelane 是什么？'),
 ("Hivelane makes your coding agents work as one team. Your main agent stays in charge while Hivelane routes each task to the agent that fits it, lets agents discuss a plan and review each other's code, hands work on when one reaches its limit, and keeps one shared memory. It runs on your own machine: Windows, Linux and macOS (Apple silicon).", 'Hivelane 让你的编程 Agent 像一个团队一样工作。主 Agent 负责统筹，Hivelane 把每个任务分给合适的 Agent，让它们讨论方案、互相审查代码，在额度用完时交接，并共享同一份记忆。它运行在你自己的电脑上：Windows、Linux 和 macOS（Apple 芯片）。'),
 ('Which coding agents does it work with?', '支持哪些编程 Agent？'),
 ("Claude Code, OpenAI Codex, OpenCode, Grok CLI and Antigravity CLI. <code>hivelane setup</code> finds the ones already on your machine and connects them. A code change you start from the control room runs on its own branch in its own git worktree, so two agents don't edit the same files.", 'Claude Code、OpenAI Codex、OpenCode、Grok CLI 和 Antigravity CLI。<code>hivelane setup</code> 会找到你电脑上已有的并连接好。从控制台发起的代码修改在单独的分支和 git worktree 里进行，两个 Agent 不会改到同一批文件。'),
 ('Do I need an API key?', '需要 API key 吗？'),
 ("No. Hivelane runs each task through the agent CLIs already installed and signed in on your machine, so it doesn't ask for a model API key. The only key you enter is Hivelane's own: the free 7-day trial key or the one you buy.", '不需要。Hivelane 通过你电脑上已安装并登录的 Agent CLI 来运行任务，不会向你要模型的 API key。你只需输入 Hivelane 自己的密钥：7 天免费试用密钥，或购买的密钥。'),
 ('Is it a replacement for Claude Code or Codex?', '它会取代 Claude Code 或 Codex 吗？'),
 ('No. Hivelane is not another coding agent: you keep talking to the CLI you like, and Hivelane sits on top of it. If you stop using Hivelane, Claude Code and Codex keep running exactly as they did.', '不会。Hivelane 不是又一个编程 Agent：你继续用自己喜欢的 CLI，Hivelane 在它上面工作。不用 Hivelane 了，Claude Code 和 Codex 也和以前一样运行。'),
 ('How is this different from running two agent terminals myself?', '和我自己开两个 Agent 终端有什么不同？'),
 ("You don't copy context between them. The next agent starts from the goal, the diff and the last checkpoint, every agent reads the same memory, and reviews go back to the writer without you in the middle.", '你不用在它们之间复制上下文。接手的 Agent 从目标、diff 和最近的检查点开始，所有 Agent 读同一份记忆，审查意见直接退回给写代码的那个，不用你在中间传。'),
 ('Does Hivelane send my code, prompts or voice anywhere?', 'Hivelane 会把我的代码、提示词或语音发到别处吗？'),
 ("No. Jobs, memory and checkpoints stay on your machine, and speech is turned into text in the browser on your computer. If you turn on server sync, facts go to your own server over SSH. Your agents talk to their own providers, as they do without Hivelane. Hivelane itself makes the license check with Dodo Payments, at most once a day, with your key and your computer's name, and once a day it looks up the newest version on yuvaanlabs.com.", '不会。任务、记忆和检查点都留在你的电脑上，语音在你电脑的浏览器里转成文字。如果开启服务器同步，事实会通过 SSH 发到你自己的服务器。你的 Agent 仍然和各自的服务商通信，和不用 Hivelane 时一样。Hivelane 自己每天最多向 Dodo Payments 验证一次许可证，发送你的密钥和电脑名称，并每天在 yuvaanlabs.com 查询一次最新版本。'),
 ('Will it merge code on its own?', '它会自己合并代码吗？'),
 ('No. A change waits on its own branch until you bring it into your project, and then it is there uncommitted, like your own edits. If you turn on pull requests for finished tasks, Hivelane opens the PR and stops there.', '不会。改动留在单独的分支上，直到你把它放进项目，而且放进来时是未提交状态，和你自己改的一样。如果你开启了完成后开 PR，Hivelane 开完 PR 就停下。'),
 ('Does it pick the next agent for me at a limit?', '额度用完时，它会替我选下一个 Agent 吗？'),
 ('In a live Claude Code or Codex session, no: it shows the agents that can take over and how much each has left, and you choose. Background jobs started with <code>--on-limit handoff</code> move to the next agent on their own.', '在 Claude Code 或 Codex 的实时会话里不会：它列出可以接手的 Agent 和各自剩余的额度，由你选。用 <code>--on-limit handoff</code> 启动的后台任务会自动交给下一个 Agent。'),
 ('Do I need a local model?', '需要本地模型吗？'),
 ('Only for two memory features: searching past decisions by meaning and merging similar facts. Those use a model you run yourself, such as Ollama. Everything else works without one.', '只有两个记忆功能需要：按语义搜索过去的决定，以及合并相似的事实。它们使用你自己运行的模型，例如 Ollama。其他功能都不需要。'),
 ('What happens when the trial ends?', '试用结束后会怎样？'),
 ("Hivelane's own tools stop with a message. Codex and Claude Code keep running exactly as they did without it. You get a reminder mail a day before.", 'Hivelane 自己的工具会停止并给出提示。Codex 和 Claude Code 照常运行。到期前一天你会收到提醒邮件。'),
 ('Is it a subscription?', '是订阅吗？'),
 ('No. Founders Edition is one payment: $29 for the first 100 buyers, then $49. One key works on 2 machines, and it keeps working for 7 days without a connection.', '不是。创始版只付一次：前 100 位买家 $29，之后 $49。一个密钥可用于 2 台电脑，断网也能继续用 7 天。'),
 # footer
 ('Put your agents on one team.', '让你的 Agent 组成一个团队'),
 ('Built by <a href="https://adityarya.dev/">Aditya Arya</a> at <a href="https://yuvaanlabs.com/">Yuvaan Labs</a>', '由 <a href="https://yuvaanlabs.com/">Yuvaan Labs</a> 的 <a href="https://adityarya.dev/">Aditya Arya</a> 开发'),
 ('>Codex to Claude Code guide</a>', '>从 Codex 换到 Claude Code 指南（英文）</a>'), ('>Privacy</a>', '>隐私</a>'), ('>Terms</a>', '>条款</a>'), ('>Refunds</a>', '>退款</a>'),
 # form and buttons
 ('That email address doesn\\u2019t look right.', '邮箱地址好像不对。'),
 ('Too many tries from here. Please wait ten minutes.', '尝试次数太多，请等十分钟再试。'),
 ('Something went wrong on our side. Please try again in a minute.', '我们这边出了点问题，请过一分钟再试。'),
 ("'You typed ' + email.slice(at + 1) + '. We changed it to ' + fixed + '. Check the address and press the button again.'", "'你输入的是 ' + email.slice(at + 1) + '，已改为 ' + fixed + '。请检查地址，然后再点一次按钮。'"),
 ("'Sending\\u2026'", "'正在发送…'"),
 ('Check your inbox for the trial key. If it isn\\u2019t there in a few minutes, look in spam.', '试用密钥已发送，请查收邮件（邮件是英文的）。几分钟内没收到的话，请看看垃圾邮件。'),
 ("btn.textContent = 'Copied'", "btn.textContent = '已复制'"), ("btn.textContent = 'Copy'", "btn.textContent = '复制'"),
]

page = src
# The FAQ data for search engines is rebuilt from the translated FAQ below.
faq_re = re.compile(r'<script type="application/ld\+json">\s*\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', re.S)
assert len(faq_re.findall(page)) == 1
page = faq_re.sub('@@FAQ@@', page)
missing = []
for en, zh in sorted(T, key=lambda p: -len(p[0])):
    if en not in page:
        missing.append(en)
    page = page.replace(en, zh)
if missing:
    sys.exit("Not on the English page any more:\n  " + "\n  ".join(missing))

plain = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
qa = re.findall(r'<summary>(.*?)</summary>\s*<p>(.*?)</p>', page, re.S)
data = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "zh-CN", "mainEntity": [
    {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in qa]}
page = page.replace('@@FAQ@@', '<script type="application/ld+json">\n  ' + json.dumps(data, ensure_ascii=False) + '\n  </script>')

# Address, links and type for the /zh/ folder.
page = page.replace('<link rel="canonical" href="https://yuvaanlabs.com/hivelane/" />', '<link rel="canonical" href="https://yuvaanlabs.com/hivelane/zh/" />')
page = page.replace('<meta property="og:url" content="https://yuvaanlabs.com/hivelane/" />', '<meta property="og:url" content="https://yuvaanlabs.com/hivelane/zh/" />\n  <meta property="og:locale" content="zh_CN" />')
page = page.replace('https://yuvaanlabs.com/hivelane/og.png', 'https://yuvaanlabs.com/hivelane/og-zh.png')
page = re.sub(r'href="(download/|codex-to-claude-code/|privacy/|terms/|refund/|favicon\.ico|favicon\.svg|apple-touch-icon\.png)"', r'href="../\1"', page)
page = re.sub(r'(src|srcset)="shots/', r'\1="../shots/', page)
page = page.replace('<a href="./zh/" lang="zh-CN" hreflang="zh-CN">中文</a>', '<a href="../" lang="en" hreflang="en">English</a>')
page = page.replace('</head>', '''<style>
    /* Chinese type: system fonts, no tight tracking, a little more air. */
    :root { --cjk: "PingFang SC", "Microsoft YaHei", "Noto Sans SC", "Noto Sans CJK SC"; --head: "Archivo", var(--cjk), sans-serif; --body: "Inter", var(--cjk), sans-serif; --mono: "JetBrains Mono", ui-monospace, var(--cjk), monospace; }
    body { line-height: 1.75; }
    h1, h2, h3 { letter-spacing: 0; } h1 { line-height: 1.16; font-size: clamp(36px, 4.9vw, 68px); } h1 span { display: inline-block; } h2 { line-height: 1.2; } h3 { line-height: 1.3; }
  </style>
</head>''', 1)
assert 'href="../" lang="en"' in page, "language link missing on the English page"

# Anything that still reads like an English sentence was added without a translation.
body = re.sub(r'<(script|style|svg|pre|code)\b.*?</\1>', ' ', page[page.index('<body'):], flags=re.S)
left = [t for t in re.findall(r'>([^<>]+)<', body) if not re.search(r'[\u4e00-\u9fff]', t) and len(re.findall(r'\b[a-z]{2,}\b', t)) >= 2 and not t.strip().startswith('--') and '@' not in t]
if left:
    sys.exit("Still in English:\n  " + "\n  ".join(x.strip() for x in left))
out = ROOT / "hivelane/zh/index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(page)
print("wrote", out, len(page), "bytes,", len(qa), "questions")
