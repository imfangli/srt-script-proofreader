# SRT Script Proofreader

[中文](#中文) · [English](#english)

## 中文

一个用于校正语音识别 SRT 字幕的 Codex Skill。

它把原始 SRT 的时间戳视为可靠依据，把预先写好的口播稿视为语义和术语参考。校正时不会机械地用口播稿覆盖字幕，而是尽量保留实际录制中的临场改动、增删和语序变化。

### 功能

- 修正语音识别产生的错字、同音字和语义错误
- 修正英文大小写、产品名、人名、缩写、数字和专业术语
- 严格保留 cue 数量、序号、顺序和时间戳
- 保留实际录音与预写稿之间的合理差异
- 删除每条字幕语义结尾处的标点，同时保留内部标点和结尾引号或括号
- 使用配套脚本校验 SRT 结构、时间戳、UTF-8 BOM 和结尾标点

### 安装

```bash
git clone https://github.com/imfangli/srt-script-proofreader.git
mkdir -p ~/.codex/skills/srt-script-proofreader
rsync -a srt-script-proofreader/skill/ ~/.codex/skills/srt-script-proofreader/
```

重新启动 Codex 或开启一个新任务，让 Skill 被重新发现。

### 使用

上传机器识别生成的 `.srt` 文件，并在提示词中粘贴准确的口播稿。例如：

```text
请使用 $srt-script-proofreader 校正我上传的 SRT。
时间戳是准确的，请参考下面的口播稿修正识别错误和专有名词。
实际录音可能没有完全照稿念，请保留合理的口语变化。

口播稿：
……
```

默认输出文件名为 `<原文件名>_corrected.srt`。

### 手动校验

校验脚本只依赖 Python 标准库，建议使用 Python 3.9 或更高版本：

```bash
python3 skill/scripts/validate_srt_preservation.py \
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

## English

A Codex Skill for proofreading ASR-generated SRT subtitles against an accurate narration script.

It treats the original SRT timestamps as authoritative and the script as a semantic and terminology reference. It preserves reasonable deviations in the actual recording instead of blindly replacing subtitle text with the draft.

### Features

- Corrects recognition errors, homophones, capitalization, names, numbers, abbreviations, and domain terminology
- Preserves cue count, indices, order, and timestamp strings exactly
- Respects spontaneous additions, omissions, and rephrasing in the recording
- Removes punctuation from the semantic end of every cue while retaining internal punctuation and closing quotation marks or brackets
- Includes a standard-library validator for structure, timestamps, UTF-8 BOM, empty cues, and terminal punctuation

### Install

```bash
git clone https://github.com/imfangli/srt-script-proofreader.git
mkdir -p ~/.codex/skills/srt-script-proofreader
rsync -a srt-script-proofreader/skill/ ~/.codex/skills/srt-script-proofreader/
```

Restart Codex or start a new task so the Skill can be rediscovered.

### Use

Upload an ASR-generated `.srt` file and include the accurate narration draft in the prompt:

```text
Use $srt-script-proofreader to correct the uploaded SRT.
The timestamps are accurate. Use the narration script below to fix
recognition errors and terminology, but preserve reasonable deviations
from the actual recording.

Narration script:
...
```

The default output name is `<source-stem>_corrected.srt`.

### Validate manually

Python 3.9 or newer is recommended. No third-party package is required.

```bash
python3 skill/scripts/validate_srt_preservation.py \
  original.srt \
  original_corrected.srt
```

## Repository layout

```text
.
├── skill/       # Installable Codex Skill
├── tests/       # Validator tests
└── .github/     # Continuous integration
```

## License

[MIT](LICENSE)
