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

# Transcribe a file with a local model

Install the Python package and make sure `ffmpeg` is available on your `PATH`:

```sh
python -m pip install vosk
ffmpeg -version
```

Download an archive for your language from the [Vosk model list](https://alphacephei.com/vosk/models)
and extract it. Pass the extracted directory to `--model`. Replace the model
and audio paths below with your own if they differ:

```sh
vosk-transcriber --model ./vosk-model-small-en-us-0.15 --input recording.mp3 --output transcript.txt
```

# Documentation

For installation instructions, examples and documentation visit [Vosk
Website](https://alphacephei.com/vosk). See also our project on
[Github](https://github.com/alphacep/vosk-api).
