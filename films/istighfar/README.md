# «هل تُبتلى رغم كثرة الاستغفار؟»: فيلم 180 ثانية، 4K، 24 إطارًا

| الملف | الوظيفة |
|---|---|
| `timeline.py` | المونتاج: 24 لقطة، 15 بطاقة نص، التدرّج اللوني |
| `cues.json` | ثانية بداية كل سطر وكل تلاوة |
| `data/narration_lines.json` | نص التعليق مشكولًا |
| `engine.py` / `render.py` / `render_all.sh` | محرك الصورة والتصيير |
| `prep.py` | التدرّج اللوني وخريطة العمق لكل صورة |
| `build_text.py` | النصوص (الآيات من ملف المصحف، لا كتابة يدوية) |
| `build_sfx.py` / `mix.py` | أصوات الطبيعة والمزج |
| `tools/check_words.py` | تفريغ آلي للتأكد من كلمات التعليق |

## استبدال الصوت بـ ElevenLabs
1. ولّد كل سطر من `data/narration_lines.json` في ملف باسمه: `s1a.mp3`، `s1b.mp3` …
2. `python3 mix.py VOICE_DIR QURAN_DIR SFX.wav OUT` — يطبع الفجوات وينبّه إلى أي تداخل.
3. ادمج الصوت الجديد دون إعادة تصيير الصورة:
   `ffmpeg -i film_4k.mp4 -i OUT/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k out.mp4`

## إعادة البناء
```
pip install numpy scipy opencv-python onnxruntime        # مع ffmpeg وNode/Playwright
python3 prep.py IMG_DIR WORK depth.onnx                   # الصور: data/images.json ، العمق: Depth-Anything-V2-small
python3 build_text.py quran.json LAYERS                   # حزمة npm: quran-json (dist/quran.json)
python3 build_sfx.py sfx.wav
WORK=WORK LAYERS=LAYERS bash render_all.sh CHUNKS 4
```
