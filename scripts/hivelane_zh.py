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
 ('Hivelane — orchestrate Claude Code, Codex and Cursor agents', 'Hivelane：让 Claude Code、Codex 等编程 Agent 协作和互审'),
 ('Your main agent stays in charge: Claude Code, Codex and Cursor in one flow, handoff at usage limits, shared memory. Windows, Linux, macOS. 7-day trial, no card.', '让 Claude Code、Codex、Antigravity 一起讨论方案、写代码、互相审查，不用你来回复制粘贴。额度快用完时自动交接，共享记忆。支持 Windows、Linux、macOS，免费试用 7 天，无需绑卡。'),
 ("Your main agent stays in charge. Hivelane routes work to Claude Code, Codex or Cursor, keeps agents out of each other's files and hands on when a seat runs low. 7-day trial, no card.", '让 Claude Code、Codex、Antigravity 一起讨论方案、写代码、互相审查，不用你来回复制粘贴。免费试用 7 天，无需绑卡。'),
 ('Hivelane: air traffic control for your coding agents. 7-day trial, no card.', 'Hivelane：编程 Agent 的空中交通管制台。免费试用 7 天，无需绑卡。'),
 ('Air traffic control for your coding agents: your main agent stays in charge while Hivelane routes tasks to the right agent, isolates workers in git worktrees, hands work on when a seat runs low and keeps one shared memory.', '编程 Agent 的空中交通管制台：主 Agent 负责统筹，Hivelane 把任务分给合适的 Agent，用 git worktree 隔离，额度不足时交接，并共享同一份记忆。'),
 # nav, hero
 ('>How it works</a>', '>工作方式</a>'), ('>Pricing</a>', '>价格</a>'), ('>Install</a>', '>安装</a>'), ('>Download</a>', '>下载</a>'),
 ('For people who run more than one coding agent', '写给同时用好几个编程 Agent 的人'),
 ("<strong>Air traffic control for Claude Code, Codex and the rest of your fleet.</strong> The agent you talk to stays in charge. Hivelane sends each task to the agent that fits it, keeps them out of each other's files, and hands the work on when a seat runs low.", '<strong>让 Claude Code、Codex 和其他 Agent 自己讨论、写代码、互相审查，你不用再来回复制粘贴。</strong>你只和一个主 Agent 对话。Hivelane 把任务分给合适的 Agent，避免它们改到同一批文件，额度快用完时把工作交给下一个。'),
 ('>Start the 7-day trial</a>', '>免费试用 7 天</a>'), ('>How it works →</a>', '>看看怎么工作 →</a>'),
 ('Local-first · Windows · Linux · macOS · no card for the trial', '本地优先 · Windows · Linux · macOS · 试用无需绑卡'), ('>Direct downloads</a>', '>直接下载</a>'),
 ('Terminal demo of Hivelane: routing a task, handing a paused task to another agent, and the shared memory', 'Hivelane 终端演示：分配任务、把暂停的任务交给另一个 Agent、共享记忆'),
 ('>route</button>', '>分配</button>'), ('>handoff</button>', '>交接</button>'), ('>memory</button>', '>记忆</button>'),
 ('Real Hivelane output. Folders, ids and numbers are an example.', '输出格式来自真实的 Hivelane，文件夹、编号和数字为示例。程序界面目前是英文。'),
 # how
 ('<div class="kicker">How it works</div>', '<div class="kicker">工作方式</div>'),
 ('One agent in charge. <span>The rest on call.</span>', '一个 Agent 统筹，<span>其他随时待命。</span>'),
 ('You keep talking to the CLI you like. Through Hivelane it can hand pieces of the job to the other agents on your machine, wait for the result, and check it. You approve what lands.', '你继续用自己喜欢的 CLI。它可以通过 Hivelane 把部分工作交给你电脑上的其他 Agent，等结果回来再检查。哪些改动能合入，由你决定。'),
 ('01 · ORCHESTRATE', '01 · 统筹'), ('<h3>Orchestrate</h3>', '<h3>统筹分工</h3>'),
 ('Your main agent delegates, and Hivelane routes each task to the installed agent whose strengths match it.', '主 Agent 派活，Hivelane 把每个任务分给已安装的、最擅长它的 Agent。'),
 ('Routing by capability: coding, review, research, audit', '按能力分配：编码、审查、调研、审计'),
 ('Effort set low, medium or high from the task', '按任务设定低、中、高三档推理强度'),
 ('Each worker in its own git worktree, with file locks', '每个 Agent 在自己的 git worktree 里工作，并有文件锁'),
 ("Workers can't delegate again, so nothing runs away", '被派活的 Agent 不能再往下派，不会失控'),
 ('02 · NEVER STALL', '02 · 不中断'), ('<h3>Never stall</h3>', '<h3>额度用完也不中断</h3>'),
 ('When a seat nears its limit, the work moves on. In a live session you get a warning and pick who takes over. Background jobs move to the next agent on their own.', '某个账号快到额度上限时，工作会继续。在实时会话里，你会收到提醒，并选择由谁接手。后台任务可以设置为自动转给下一个 Agent。'),
 ('Usage read the way each CLI reads it', '读取用量的方式和各个 CLI 自己的一样'),
 ('The next agent starts from the goal, the diff and the last checkpoint', '接手的 Agent 从目标、diff 和最近的检查点开始'),
 ('<code>hivelane resume</code> from any terminal', '<code>hivelane resume</code> 在任意终端都能用'),
 ('Says "usage unknown" instead of inventing a number', '读不到用量时直接显示 "usage unknown"，不编数字'),
 ('03 · REMEMBER', '03 · 记忆'), ('<h3>Remember</h3>', '<h3>共享记忆</h3>'),
 ('One memory shared by every agent and every session, local-first: it lives in a database on your machine. The next agent knows why, not only what changed.', '所有 Agent、所有会话共用一份记忆，保存在你电脑上的数据库里。下一个 Agent 不只知道改了什么，也知道为什么这样改。'),
 ('Checkpoints and decisions saved as agents work', '工作过程中保存检查点和决策'),
 ('Search past decisions by meaning, with a local model such as Ollama', '用 Ollama 等本地模型，按语义搜索过去的决策'),
 ('Similar facts merged only after you see a preview, with undo', '相似的记录先给你预览再合并，并且可以撤销'),
 ('Optional sync across machines via your own server', '可选：通过你自己的服务器在多台电脑间同步'),
 # discuss
 ('Discuss · new in 1.2.0', '讨论 · 1.2.0 新功能'),
 ('Let them argue <span>before anyone writes code.</span>', '先让它们讨论，<span>再动手写代码。</span>'),
 ("Ask a question. Two or three agents from different providers read your code and answer alone, then pick holes in each other's plans. One of them writes the final plan. You watch it as a group chat, and you can join in.", '你提一个问题，两三个不同厂商的 Agent 会先读代码、各自作答，再互相挑毛病，最后由其中一个写出最终方案。整个过程像群聊一样，你可以旁观，也可以插话。'),
 ('Answers come in blind, so nobody just agrees with the first idea', '第一轮互相看不到答案，不会只是附和第一个想法'),
 ('They can wait for you after the answers, so your say reaches all of them', '作答之后可以停下来等你，你的意见所有 Agent 都会看到'),
 ('Hivelane counts who chose which plan. If they split, you decide', 'Hivelane 统计谁选了哪个方案。意见不一致时，由你决定'),
 ('You can give your agents names of your own', '可以给你的 Agent 起自己的名字'),
 ('No code is changed. The review loop below can build the plan', '讨论不会改动代码。定好的方案可以交给下面的互审循环去实现'),
 ('discuss "question" --chat', 'discuss "你的问题" --chat'),
 ('A real Hivelane discussion, shortened: three agents answer, the human speaks, and two agents give up their own plan', '一次真实的 Hivelane 讨论（有删减）：三个 Agent 作答，用户发言，两个 Agent 放弃了自己的方案'),
 ('<span>discussion</span>', '<span>讨论</span>'),
 ('People miss it when a long job finishes. How should Hivelane tell them?', '长任务跑完了，用户经常没注意到。Hivelane 该怎么通知他们？'),
 ('Everyone answers alone', '各自作答'),
 ('</b>Plan A</div>', '</b>方案 A</div>'), ('</b>Plan B</div>', '</b>方案 B</div>'), ('</b>Plan C</div>', '</b>方案 C</div>'),
 ('Show a native desktop notification when a background job finishes or fails.', '后台任务完成或失败时，弹出系统原生的桌面通知。'),
 ('Ship opt-in native desktop notifications for completed and failed jobs.', '为完成和失败的任务提供原生桌面通知，由用户自行开启。'),
 ('Native OS notifications reach humans in other windows without a daemon or new dependency.', '系统原生通知能提醒正在看其他窗口的人，不需要守护进程，也不用新增依赖。'),
 ('On by default, please. Nobody turns on a setting they have never heard of. And one notification per discussion, not seven.', '请默认开启。没人会去打开一个自己没听说过的设置。另外，每次讨论只发一条通知，别发七条。'),
 ("They read each other's plans", '互相看方案'),
 ('on Plan B, their own', '评自己的方案 B'), ('on Plan C, their own', '评自己的方案 C'),
 ('Withdraw it. Opt-in contradicts the human requirement.', '撤回。让用户自行开启，和用户的要求矛盾。'),
 ('Over-engineered and buggy.', '过度设计，而且有 bug。'),
 ('Goes with <b>Plan A</b> by Claude Code', '改选 Claude Code 的<b>方案 A</b>'),
 ('All agents chose the same plan. Claude Code writes the final one.', '所有 Agent 选了同一个方案，由 Claude Code 写最终版。'),
 ("A real run on Hivelane's own code, shortened.", '在 Hivelane 自己的代码上真实运行的一次讨论，原文是英文，这里做了翻译和删减。'),
 # loop
 ('<div class="kicker">Review loop</div>', '<div class="kicker">互审循环</div>'),
 ('You pay three AIs. <span>Why are you the messenger?</span>', '付费用着三个 AI，<span>为什么还要你来传话？</span>'),
 ('Ask once. One agent writes the code, your tests run, and agents from other providers review the diff. What they find goes straight back to the writer. You get the finished branch, not the copy-paste.', '只需说一次需求。一个 Agent 写代码，跑你的测试，再由其他厂商的 Agent 审查 diff，发现的问题直接退回给写代码的那个。你拿到的是完成的分支，不用再复制粘贴。'),
 ('An approval never overrides a failing test', '测试没过，审查通过也不算数'),
 ('Up to three rounds by default. If they still disagree, you decide', '默认最多三轮。如果还有分歧，由你决定'),
 ('Each round is a commit on its own branch, and nothing is merged', '每一轮都是独立分支上的一个 commit，不会自动合并'),
 ('Ask for it in plain words from Claude Code or Codex', '在 Claude Code 或 Codex 里直接用自然语言提出即可'),
 ('Example of a Hivelane review loop: Codex writes, Claude and Antigravity review', 'Hivelane 互审循环示例：Codex 写代码，Claude 和 Antigravity 审查'),
 ('<span>review loop</span>', '<span>互审循环</span>'),
 ("Example run, shortened. The format is Hivelane's own.", '示例，有删减。输出格式来自 Hivelane。'),
 # remote
 ('<div class="kicker">Remote</div>', '<div class="kicker">远程</div>'),
 ('Laptop and server, <span>one fleet.</span>', '笔记本和服务器，<span>一起干活。</span>'),
 ('Run agents on more than one machine? Connect them through your own server over SSH. Nothing goes through Yuvaan Labs.', '在多台机器上跑 Agent？通过你自己的服务器用 SSH 连起来，数据不经过 Yuvaan Labs。'),
 ("<strong>Send work across machines.</strong>", '<strong>跨机器派活。</strong>'),
 ("puts a job on your server's queue.", '把任务放进你服务器上的队列，'),
 ('on your laptop picks it up, runs it with that agent and reports back.', '在你的笔记本上取走任务，用指定的 Agent 运行并汇报结果。'),
 ('shows where each job is. Workers commit locally if you ask, and never push.', '可以查看每个任务的进度。你要求时才会在本地 commit，从不 push。'),
 ('<strong>One memory on every machine.</strong> Facts your agents save go to your server, and each machine pulls the combined summary, so the agent on your laptop knows what the one on your server decided.', '<strong>每台机器共用一份记忆。</strong>Agent 保存的信息会同步到你的服务器，每台机器再拉取汇总，所以笔记本上的 Agent 知道服务器上的 Agent 做过什么决定。'),
 ('<strong>Offline is fine.</strong> Facts wait in a local queue and go up when the connection is back.', '<strong>断网也没关系。</strong>信息先留在本地队列，恢复连接后再上传。'),
 ('<strong>Your server, your data.</strong> A small script on the server decides where facts live: Postgres, SQLite or plain files.', '<strong>你的服务器，你的数据。</strong>服务器上的一个小脚本决定信息存在哪里：Postgres、SQLite 或普通文件。'),
 # box
 ('<div class="kicker">Also in the box</div>', '<div class="kicker">更多功能</div>'),
 ('The parts you notice <span>on the second day.</span>', '用到第二天，<span>你会注意到这些。</span>'),
 ('Small things that keep a fleet of agents from turning into a mess.', '这些小功能让一群 Agent 不至于乱成一团。'),
 ('Auto handoff for background jobs <i>', '后台任务自动交接 <i>'),
 ("A background job that hits its seat limit moves itself to the next agent, in the same worktree, with its diff and checkpoint. You don't have to be there.", '后台任务撞上额度上限时，会带着 diff 和检查点，在同一个 worktree 里转给下一个 Agent。你不用守着。'),
 ('Review gate and pull requests', '审查关卡和 PR'),
 ("Finished worker jobs can be checked and opened as a PR. Hivelane never merges on its own, and won't publish when checks fail or the diff looks like it holds a secret.", '完成的任务可以先检查，再开成 PR。Hivelane 从不自动合并；检查没过，或 diff 里疑似有密钥时，也不会发布。'),
 ('Decision holds', '等你拍板'),
 ('When a task needs your call, the agent records a hold with the options and waits for you, instead of guessing. Holds survive restarts.', '任务需要你决定时，Agent 会记下选项并等你，而不是自己猜。重启后依然保留。'),
 ('Supervision inbox', '任务收件箱'),
 ('Background jobs report back when they finish or fail, even across a restart, so nothing ends silently.', '后台任务完成或失败都会汇报，重启后也一样，不会悄无声息地结束。'),
 ('Provider cooldowns <i>', '额度冷却 <i>'),
 ("When a provider says the quota is gone, Hivelane notes the cooldown and stops sending that account work until it's back.", '厂商提示额度用完时，Hivelane 会记下冷却时间，恢复之前不再给这个账号派活。'),
 ('</code> shows them.', '</code> 可以查看。'),
 ('Control room <i>', '控制台 <i>'),
 ('opens a page on your machine where you choose who leads, codes and reviews, start and stop jobs, give a project its rules, and see the tokens of each job. Speak a task instead of typing it, and put a finished change into your project with one button.', '会在本机打开一个页面：选择由谁统筹、编码和审查，启动或停止任务，为项目设定规则，并查看每个任务的 token 用量。任务可以直接说出来，完成的改动点一下按钮就能放进你的项目。'),
 ('Agents that talk', 'Agent 之间互通消息'),
 ("An event bus lets agents publish and subscribe to each other's updates, instead of you copying messages between terminals.", '通过事件总线，Agent 可以发布和订阅彼此的更新，不用你在终端之间复制消息。'),
 ('Focus overlap check', '工作重叠检查'),
 ("Each agent declares what it's working on. Hivelane flags it when two local agents head for the same files.", '每个 Agent 声明自己在做什么。两个本地 Agent 要改同一批文件时，Hivelane 会提醒。'),
 ('Setup in one command', '一条命令完成配置'),
 ("finds the coding CLIs on your machine and connects them. <code>hivelane doctor</code> tells you what's working.", '会找到你电脑上的编程 CLI 并连接好。<code>hivelane doctor</code> 告诉你哪些已经正常。'),
 # agents
 ('<div class="kicker">Agents</div>', '<div class="kicker">支持的 Agent</div>'),
 ('Works with the agents <span>you already use.</span>', '支持你<span>已经在用的 Agent。</span>'),
 ('Built around Claude Code and Codex. <code class="inline">hivelane setup</code> finds the rest on your machine.', '以 Claude Code 和 Codex 为核心，<code class="inline">hivelane setup</code> 会找到你电脑上的其他 Agent。'),
 ('aria-label="Supported agents"', 'aria-label="支持的 Agent"'),
 # pricing
 ('<div class="kicker">Pricing</div>', '<div class="kicker">价格</div>'),
 ('Try it for a week. <span>Pay once.</span>', '先试一周，<span>一次付费。</span>'),
 ("The trial is the full product. If you keep it, it's one payment, not a subscription.", '试用版就是完整版。想继续用，只需付一次钱，不是订阅。'),
 ('<div class="name">Trial</div>', '<div class="name">试用</div>'), ('<small>7 days</small>', '<small>7 天</small>'),
 ('No card. One trial per email address.', '无需绑卡。每个邮箱可试用一次。'),
 ('<li>Everything in Hivelane</li>', '<li>Hivelane 全部功能</li>'),
 ('Key by email, works on 2 machines', '密钥通过邮件发送，可用于 2 台电脑'),
 ('When it ends, Codex and Claude Code keep working as before', '试用结束后，Codex 和 Claude Code 照常使用'),
 ('Email for the trial key', '接收试用密钥的邮箱'), ('>Email me a key</button>', '>把密钥发给我</button>'),
 ('<small>one-time</small>', '<small>一次性付费</small>'),
 ('For the first 100 buyers, then $49. No subscription.', '前 100 位买家的价格，之后为 $49。不是订阅。'),
 ('Routing and dispatch across your agents', '在多个 Agent 之间分配和派发任务'), ('Handoff when a seat runs low', '额度不足时交接'),
 ('Shared memory, synced across your machines', '共享记忆，多台电脑同步'),
 ('Send jobs from your server to your laptop agents', '从服务器派活给笔记本上的 Agent'),
 ('Worktrees, file locks, review gate and PRs', 'worktree、文件锁、审查关卡和 PR'), ('One key, 2 machines', '一个密钥，2 台电脑'), ('Works 7 days offline', '可离线使用 7 天'),
 ('>Get Founders Edition for $29</a>', '>$29 购买 Founders Edition</a>'),
 ('Checkout by Dodo Payments. Your license key arrives by email. <a href="refund/">14-day refund</a>.', '由 Dodo Payments 收款，许可证密钥通过邮件发送。<a href="refund/">14 天内可退款</a>（英文）。'),
 # install
 ('<div class="kicker">Install</div>', '<div class="kicker">安装</div>'), ('One line to install.', '一行命令安装。'),
 ('64-bit Windows, Linux (x64, glibc 2.35+, e.g. Ubuntu 22.04 or newer) or a Mac with Apple silicon (M1 or newer). Nothing else to install. Use the key from your trial or purchase email.', '支持 64 位 Windows、Linux（x64，glibc 2.35 以上，例如 Ubuntu 22.04 或更新版本）和 Apple 芯片的 Mac（M1 或更新）。不需要安装其他东西。密钥在试用或购买邮件里。'),
 ('<h3>Windows (PowerShell)</h3>', '<h3>Windows（PowerShell）</h3>'), ('<h3>macOS and Linux</h3>', '<h3>macOS 和 Linux</h3>'),
 ('>Copy</button>', '>复制</button>'), ('<h3>Then, in a new terminal</h3>', '<h3>然后打开一个新终端</h3>'), ('&lt;your key&gt;', '&lt;你的密钥&gt;'),
 ('The installer checks the download, connects Hivelane to the agent CLIs it finds and adds it to your PATH. Restart your agent sessions so they load Hivelane. <code>hivelane doctor</code> checks that everything is connected. Run the same line again to update; your data and license are kept.', '安装程序会校验下载的文件，连接找到的 Agent CLI，并把 Hivelane 加入 PATH。请重启 Agent 会话来加载 Hivelane。<code>hivelane doctor</code> 会检查连接是否正常。更新时再运行一次同样的命令，数据和许可证都会保留。'),
 ('<h3>One extra step for Codex</h3>', '<h3>Codex 需要多一步</h3>'),
 ("Codex only runs hooks you have trusted. Start <code>codex</code>, run <code>/hooks</code> and trust the Hivelane hooks. Without this, Codex sessions don't get the usage warning.", 'Codex 只运行你信任过的 hook。启动 <code>codex</code>，输入 <code>/hooks</code>，信任 Hivelane 的 hook。否则 Codex 会话里收不到用量提醒。'),
 ('<h3>Moving to another computer</h3>', '<h3>换电脑</h3>'),
 ('Run <code>hivelane deactivate</code> on the old one to free its slot, then <code>hivelane activate</code> on the new one.', '在旧电脑上运行 <code>hivelane deactivate</code> 释放名额，再到新电脑上运行 <code>hivelane activate</code>。'),
 ('<h3>Help</h3>', '<h3>帮助</h3>'),
 ('Write to <a href="mailto:support@yuvaanlabs.com">support@yuvaanlabs.com</a>. I read every mail.', '请写信到 <a href="mailto:support@yuvaanlabs.com">support@yuvaanlabs.com</a>，每封邮件我都会看。'),
 # faq
 ('<h2>Questions</h2>', '<h2>常见问题</h2>'),
 ('What is Hivelane?', 'Hivelane 是什么？'),
 ('Hivelane is air traffic control for your coding agents. Your main agent stays in charge while Hivelane routes each task to the agent that fits it, runs workers in their own git worktrees, hands work on when a seat runs low, and keeps one shared memory. Built around Claude Code and Codex. Local-first. Windows, Linux and macOS (Apple silicon). 7-day trial, no card.', 'Hivelane 相当于编程 Agent 的空中交通管制台。主 Agent 负责统筹，Hivelane 把每个任务分给合适的 Agent，让它们各自在独立的 git worktree 里工作，额度不足时交接，并共享同一份记忆。以 Claude Code 和 Codex 为核心，本地优先，支持 Windows、Linux 和 macOS（Apple 芯片）。免费试用 7 天，无需绑卡。'),
 ('Which coding agents does it work with?', '支持哪些编程 Agent？'),
 ("Claude Code, OpenAI Codex, Cursor Agent, Antigravity CLI and Grok CLI. <code>hivelane setup</code> finds the ones already on your machine and connects them, and routing is built around Claude Code and Codex. Each worker runs in its own git worktree with file locks, so two agents don't edit the same files.", 'Claude Code、OpenAI Codex、Cursor Agent、Antigravity CLI 和 Grok CLI。<code>hivelane setup</code> 会找到你电脑上已有的并连接好，任务分配以 Claude Code 和 Codex 为核心。每个 Agent 在自己的 git worktree 里运行，并有文件锁，两个 Agent 不会改同一批文件。'),
 ('Do I need an API key?', '需要 API key 吗？'),
 ("No. Hivelane runs each task through the agent CLIs already installed and signed in on your machine, so it doesn't ask for a model API key. The only key you enter is Hivelane's own: the free 7-day trial key or the one you buy.", '不需要。Hivelane 通过你电脑上已安装并登录的 Agent CLI 来运行任务，不会向你要模型的 API key。你只需输入 Hivelane 自己的密钥：7 天免费试用密钥，或购买的密钥。'),
 ('Is Hivelane a replacement for Claude Code or Codex?', 'Hivelane 会取代 Claude Code 或 Codex 吗？'),
 ('No. Hivelane is not another coding agent: you keep talking to the CLI you like, and Hivelane sits on top of it, routing pieces of the job to the other agents on your machine. <code>hivelane setup</code> connects the CLIs already installed, and if you stop using Hivelane, Claude Code and Codex keep running exactly as they did.', '不会。Hivelane 不是又一个编程 Agent。你继续用自己喜欢的 CLI，Hivelane 在它之上把部分工作分给你电脑上的其他 Agent。<code>hivelane setup</code> 连接已安装的 CLI；停用 Hivelane 后，Claude Code 和 Codex 照常运行。'),
 ('How is this different from running two agent terminals myself?', '和我自己开两个 Agent 终端有什么区别？'),
 ("You keep one conversation. Your main agent stays in charge and Hivelane does the routing, so you don't copy context between terminals: the next agent starts from the goal, the diff and the last checkpoint, and every agent reads the same memory. You still approve what lands, and Hivelane never merges on its own.", '你只需要一个对话。主 Agent 统筹，Hivelane 负责分配，你不用在终端之间复制上下文：下一个 Agent 从目标、diff 和最近的检查点开始，所有 Agent 读同一份记忆。哪些改动合入仍由你决定，Hivelane 从不自动合并。'),
 ('Does Hivelane send my code or prompts anywhere?', 'Hivelane 会把我的代码或提示词发到别处吗？'),
 ("No. Hivelane is local-first. Routing, memory and checkpoints stay on your machine; if you turn on server sync, facts go to your own server over SSH. Usage is read from the sign-in your agent CLIs already keep, the same way the CLI reads it. The only thing Hivelane itself sends is the license check to Dodo Payments, at most once a day: your key and your computer's name. Handoff data has access tokens and credentials stripped out.", '不会。Hivelane 本地优先，任务分配、记忆和检查点都留在你的电脑上；如果开启服务器同步，信息会通过 SSH 发到你自己的服务器。用量通过 Agent CLI 已有的登录状态读取，和 CLI 自己的方式一样。Hivelane 本身只发送许可证校验给 Dodo Payments，每天最多一次，内容是你的密钥和电脑名称。交接数据会去掉访问令牌和凭据。当然，各个 Agent CLI 仍会照常把内容发给各自的模型厂商。'),
 ('What happens when the trial ends?', '试用结束后会怎样？'),
 ('The Hivelane tools, dispatch and <code>hivelane resume</code> stop with a message, and the session hooks go quiet. Codex and Claude Code keep running exactly as they did without Hivelane. You get a reminder mail a day before.', 'Hivelane 的工具、任务派发和 <code>hivelane resume</code> 会停止并给出提示，会话 hook 也不再出声。Codex 和 Claude Code 照常运行。到期前一天你会收到提醒邮件。'),
 ('Does it pick the next agent for me?', '它会替我选下一个 Agent 吗？'),
 ('In a live Claude Code or Codex session, no: it shows the agents that can take over and how much each has left, and you choose. Background jobs started with <code>--on-limit handoff</code> move to the next agent on their own. The seat that ran low is never picked.', '在 Claude Code 或 Codex 的实时会话里不会：它会列出可以接手的 Agent 和各自的剩余额度，由你选择。用 <code>--on-limit handoff</code> 启动的后台任务会自动转给下一个 Agent。额度不足的那个账号不会被选中。'),
 ('Do I need a local model?', '需要本地模型吗？'),
 ('Only for two memory features: searching past decisions by meaning and merging similar facts. Those use a model you run yourself, such as Ollama, so nothing leaves your machine. Everything else works without one.', '只有两个记忆功能需要：按语义搜索过去的决策，以及合并相似的记录。它们使用你自己运行的模型，例如 Ollama，数据不会离开你的电脑。其他功能都不需要。'),
 ('Is it a subscription?', '是订阅制吗？'),
 ('No. Founders Edition is one payment: $29 for the first 100 buyers, then $49. One key works on 2 machines.', '不是。Founders Edition 只需付一次：前 100 位买家 $29，之后 $49。一个密钥可用于 2 台电脑。'),
 ("What if I'm offline?", '断网了怎么办？'),
 ('Hivelane keeps working for 7 days without a connection. The license is checked at most once a day.', '没有网络时 Hivelane 仍可使用 7 天。许可证每天最多校验一次。'),
 ('Does it work on Mac and Linux?', '支持 Mac 和 Linux 吗？'),
 ('Yes. Windows, Linux and Macs with Apple silicon (M1 or newer) each have a one-line installer, built and tested on every release.', '支持。Windows、Linux 和 Apple 芯片的 Mac（M1 或更新）都有一行安装命令，每个版本都会构建和测试。'),
 ('Will it merge code on its own?', '它会自动合并代码吗？'),
 ("No. If you turn on pull requests for finished tasks, Hivelane opens the PR and stops there. It won't publish when checks fail or when the diff looks like it contains a secret.", '不会。如果你为完成的任务开启 PR，Hivelane 开好 PR 就停下。检查没过，或 diff 里疑似有密钥时，不会发布。'),
 # footer
 ('Built by <a href="https://adityarya.dev/">Aditya Arya</a>, who runs these agents every day. Made by <a href="https://yuvaanlabs.com/">Yuvaan Labs</a>.', '由每天都在用这些 Agent 的 <a href="https://adityarya.dev/">Aditya Arya</a> 开发，<a href="https://yuvaanlabs.com/">Yuvaan Labs</a> 出品。'),
 ('>Codex to Claude Code guide</a>', '>Codex 转 Claude Code 指南（英文）</a>'), ('>Privacy</a>', '>隐私</a>'), ('>Terms</a>', '>条款</a>'), ('>Refunds</a>', '>退款</a>'),
 # scripts
 ('the Claude seat runs low halfway through a task', '任务做到一半，Claude 的额度快用完了'), ('any agent, any session, same memory', '任何 Agent、任何会话，同一份记忆'),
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

# Chinese visitors come for agents that discuss and review each other: show that first.
sec = lambda i: re.search(r'  <section id="%s">.*?</section>\n\n' % i, page, re.S).group(0)
how, discuss, loop = sec('how'), sec('discuss'), sec('review-loop')
assert how + discuss + loop in page
page = page.replace(how + discuss + loop, loop + discuss + how)
page = page.replace('定好的方案可以交给下面的互审循环去实现', '定好的方案可以交给上面的互审循环去实现')

# Address, links and type for the /zh/ folder.
page = page.replace('<link rel="canonical" href="https://yuvaanlabs.com/hivelane/" />', '<link rel="canonical" href="https://yuvaanlabs.com/hivelane/zh/" />')
page = page.replace('<meta property="og:url" content="https://yuvaanlabs.com/hivelane/" />', '<meta property="og:url" content="https://yuvaanlabs.com/hivelane/zh/" />\n  <meta property="og:locale" content="zh_CN" />')
page = page.replace('https://yuvaanlabs.com/hivelane/og.png', 'https://yuvaanlabs.com/hivelane/og-zh.png')
page = re.sub(r'href="(download/|codex-to-claude-code/|privacy/|terms/|refund/|favicon\.ico|favicon\.svg|apple-touch-icon\.png)"', r'href="../\1"', page)
page = page.replace('<a href="./zh/" lang="zh-CN" hreflang="zh-CN">中文</a>', '<a href="../" lang="en" hreflang="en">English</a>')
page = page.replace('</head>', '''<style>
    /* Chinese type: system fonts, no tight or wide tracking, a little more air. */
    :root { --cjk: "PingFang SC", "Microsoft YaHei", "Noto Sans SC", "Noto Sans CJK SC"; --head: "Space Grotesk", var(--cjk), sans-serif; --mono: "JetBrains Mono", ui-monospace, var(--cjk), monospace; }
    body { font-family: "Inter", var(--cjk), sans-serif; line-height: 1.75; }
    h2 { letter-spacing: 0; line-height: 1.25; }
    h2 span { display: inline-block; }
    .eyebrow, .kicker, .plan .name, .strip-head { letter-spacing: .04em; text-transform: none; }
    .lede { max-width: 30em; }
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
