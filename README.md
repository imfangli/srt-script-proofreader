# SRT Script Proofreader

[中文](#中文) · [English](#english)

## 中文

一个遵循开放 [Agent Skills 规范](https://agentskills.io/specification) 的通用 Skill，用于结合准确口播稿校正语音识别生成的 SRT 字幕。

它不绑定特定模型、厂商或智能体产品。任何支持 Agent Skills / `SKILL.md` 格式的智能体客户端，都可以发现并使用它。

原始 SRT 的时间戳被视为可靠依据，预先写好的口播稿则作为语义和术语参考。校正时不会机械地用口播稿覆盖字幕，而是尽量保留实际录制中的临场改动、增删和语序变化。

### 功能

- 修正语音识别产生的错字、同音字和语义错误
- 修正英文大小写、产品名、人名、缩写、数字和专业术语
- 严格保留 cue 数量、序号、顺序和时间戳
- 保留实际录音与预写稿之间的合理差异
- 删除每条字幕语义结尾处的标点，同时保留内部标点和结尾引号或括号
- 使用配套脚本校验 SRT 结构、时间戳、UTF-8 BOM 和结尾标点

### 通用安装

Agent Skills 规范定义了 Skill 的文件格式，但不同客户端使用不同的技能发现目录。选择以下任一方式：

1. 将仓库克隆到客户端配置的技能目录：

   ```bash
   git clone https://github.com/imfangli/srt-script-proofreader.git \
     /path/to/your-agent/skills/srt-script-proofreader
   ```

2. 将仓库克隆到任意位置，然后在客户端中把该目录注册为 Skill：

   ```bash
   git clone https://github.com/imfangli/srt-script-proofreader.git
   ```

3. 如果客户端支持从 GitHub 或 URL 安装 Skill，直接提供：

   ```text
   https://github.com/imfangli/srt-script-proofreader
   ```

安装后的目录名应为 `srt-script-proofreader`，且 `SKILL.md` 应位于该目录根部。具体的技能目录和导入方式请参考所用智能体客户端的文档。

### 使用

上传机器识别生成的 `.srt` 文件，并在提示词中粘贴准确的口播稿。例如：

```text
请使用 srt-script-proofreader Skill 校正我提供的 SRT。
时间戳是准确的，请参考下面的口播稿修正识别错误和专有名词。
实际录音可能没有完全照稿念，请保留合理的口语变化。

口播稿：
……
```

默认输出文件名为 `<原文件名>_corrected.srt`。

### 手动校验

校验脚本只依赖 Python 标准库，需要 Python 3.9 或更高版本：

```bash
python3 scripts/validate_srt_preservation.py \
  original.srt \
  original_corrected.srt
```

校验器会检查：

- cue 数量、序号和时间戳是否与原文件完全一致
- 字幕文本是否为空
- UTF-8 BOM 是否按要求保留
- 每条字幕结尾是否仍有标点

### 适用范围

- 输入 SRT 应采用 UTF-8 编码，可带或不带 BOM
- 本 Skill 使用“准确口播稿 + ASR 字幕”进行语义校正，不负责音频转写
- 校正质量取决于口播稿、ASR 文本和上下文提供的信息
- 客户端需要支持 Agent Skills 或能够读取 `SKILL.md` 并运行配套脚本

## English

A portable Skill that follows the open [Agent Skills specification](https://agentskills.io/specification) and proofreads ASR-generated SRT subtitles against an accurate narration script.

It is not tied to a specific model, vendor, or agent product. Any Agent Skills-compatible client can discover and use it.

The original SRT timestamps are treated as authoritative, while the narration draft acts as a semantic and terminology reference. The Skill preserves reasonable deviations in the actual recording instead of blindly replacing subtitle text with the draft.

### Features

- Corrects recognition errors, homophones, capitalization, names, numbers, abbreviations, and domain terminology
- Preserves cue count, indices, order, and timestamp strings exactly
- Respects spontaneous additions, omissions, and rephrasing in the recording
- Removes punctuation from the semantic end of every cue while retaining internal punctuation and closing quotation marks or brackets
- Includes a standard-library validator for structure, timestamps, UTF-8 BOM, empty cues, and terminal punctuation

### Generic installation

The Agent Skills specification defines the Skill format, while each client chooses its own discovery directories. Use any of these approaches:

1. Clone the repository into a skills directory recognized by the client:

   ```bash
   git clone https://github.com/imfangli/srt-script-proofreader.git \
     /path/to/your-agent/skills/srt-script-proofreader
   ```

2. Clone it anywhere and register the directory with the client:

   ```bash
   git clone https://github.com/imfangli/srt-script-proofreader.git
   ```

3. If the client supports installing Skills from GitHub or a URL, provide:

   ```text
   https://github.com/imfangli/srt-script-proofreader
   ```

The installed directory should be named `srt-script-proofreader`, with `SKILL.md` at its root. Consult the client documentation for its exact skills directory or import command.

### Use

Upload an ASR-generated `.srt` file and include the accurate narration draft in the prompt:

```text
Use the srt-script-proofreader Skill to correct the provided SRT.
The timestamps are accurate. Use the narration script below to fix
recognition errors and terminology, but preserve reasonable deviations
from the actual recording.

Narration script:
...
```

The default output name is `<source-stem>_corrected.srt`.

### Validate manually

The validator requires Python 3.9 or newer and has no third-party dependencies:

```bash
python3 scripts/validate_srt_preservation.py \
  original.srt \
  original_corrected.srt
```

## Repository layout

```text
.
├── SKILL.md     # Agent Skills metadata and instructions
├── scripts/     # Bundled validator
└── tests/       # Validator tests
```

## License

[MIT](LICENSE)
