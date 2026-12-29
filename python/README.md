This is a Python module for Vosk.

Vosk is an offline open source speech recognition toolkit. It enables
speech recognition for 20+ languages and dialects - English, Indian
English, German, French, Spanish, Portuguese, Chinese, Russian, Turkish,
Vietnamese, Italian, Dutch, Catalan, Arabic, Greek, Farsi, Filipino,
Ukrainian, Kazakh, Swedish, Japanese, Esperanto, Hindi, Czech, Polish.
More to come.

Vosk models are small (50 Mb) but provide continuous large vocabulary
transcription, zero-latency response with streaming API, reconfigurable
vocabulary and speaker identification.

Vosk supplies speech recognition for chatbots, smart home appliances,
virtual assistants. It can also create subtitles for movies,
transcription for lectures and interviews.

Vosk scales from small devices like Raspberry Pi or Android smartphone to
big clusters.

# Transcribing a clip

To transcribe 10 seconds starting 12.5 seconds into a recording, run

```sh
vosk-transcriber -i interview.wav --time_off 12.5 --duration 10 -t srt
```

Both options accept decimal seconds. The offset must be non-negative and
the duration must cover at least one sample at 16 kHz. Omit the offset to
start at the beginning or the duration to continue to the end. SRT and JSON
timestamps are relative to the start of the clip. For a directory, the same
range applies to each file.

# Documentation

For installation instructions, examples and documentation visit [Vosk
Website](https://alphacephei.com/vosk). See also our project on
[Github](https://github.com/alphacep/vosk-api).
