"""
test_apis.py — Phase 1A verification: Validates all APIs and dependencies.

Run:  python tests/test_apis.py
Expected:  All 4 checks PASS ✅
"""
import sys
import os
import asyncio

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import GEMINI_API_KEY, TTS_VOICE_EN, TTS_VOICE_HI, TTS_VOICE_TE, AUDIO_DIR

PASS = "✅ PASS"
FAIL = "❌ FAIL"
WARN = "⚠️  WARN"

results = []

# ─── 1. Gemini Pro API ────────────────────────────────────────────────────────
print("\n" + "="*60)
print("CHECK 1: Gemini Pro API")
print("="*60)
try:
    import google.generativeai as genai
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
        print(f"{FAIL} GEMINI_API_KEY not set in .env")
        results.append(("Gemini Pro", "FAIL", "API key missing"))
    else:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content("Say exactly: 'MedSimplify API Test OK'")
        text = response.text.strip()
        print(f"  Response: {text}")
        if "OK" in text or "MedSimplify" in text:
            print(f"{PASS} Gemini Pro API is working")
            results.append(("Gemini Pro", "PASS", text[:50]))
        else:
            print(f"{WARN} Gemini responded but unexpected output: {text}")
            results.append(("Gemini Pro", "WARN", text[:50]))
except Exception as e:
    print(f"{FAIL} Gemini Pro error: {e}")
    results.append(("Gemini Pro", "FAIL", str(e)[:80]))

# ─── 2. EasyOCR (Local — No API Key) ─────────────────────────────────────────
print("\n" + "="*60)
print("CHECK 2: EasyOCR (Local OCR Engine)")
print("="*60)
try:
    import easyocr
    print("  Loading EasyOCR model (first time may take 30-60s)...")
    reader = easyocr.Reader(['en'], gpu=False, verbose=False)
    # Test with a simple in-memory test (just import/init check)
    print(f"{PASS} EasyOCR loaded successfully (English model ready)")
    results.append(("EasyOCR", "PASS", "Model loaded"))
except ImportError:
    print(f"{FAIL} EasyOCR not installed. Run: pip install easyocr")
    results.append(("EasyOCR", "FAIL", "Not installed"))
except Exception as e:
    print(f"{WARN} EasyOCR init warning: {e}")
    results.append(("EasyOCR", "WARN", str(e)[:80]))

# ─── 3. edge-tts (Free Microsoft Neural TTS) ─────────────────────────────────
print("\n" + "="*60)
print("CHECK 3: edge-tts (Free Microsoft Neural TTS)")
print("="*60)
async def test_edge_tts():
    try:
        import edge_tts
        os.makedirs(AUDIO_DIR, exist_ok=True)
        test_path = os.path.join(AUDIO_DIR, "test_tts.mp3")
        communicate = edge_tts.Communicate(
            "MedSimplify TTS test OK. Your health, simplified.",
            TTS_VOICE_EN
        )
        await communicate.save(test_path)
        if os.path.exists(test_path) and os.path.getsize(test_path) > 1000:
            print(f"{PASS} edge-tts English voice working → {test_path}")
            print(f"  File size: {os.path.getsize(test_path)} bytes")
            os.remove(test_path)
            return ("PASS", "English voice generated")
        else:
            return ("FAIL", "Audio file too small or missing")
    except ImportError:
        return ("FAIL", "edge-tts not installed")
    except Exception as e:
        return ("FAIL", str(e)[:80])

tts_result = asyncio.run(test_edge_tts())
if tts_result[0] == "PASS":
    results.append(("edge-tts TTS", "PASS", tts_result[1]))
else:
    print(f"{FAIL} edge-tts error: {tts_result[1]}")
    results.append(("edge-tts TTS", "FAIL", tts_result[1]))

# ─── 4. Deep Translator (Free Translation Fallback) ───────────────────────────
print("\n" + "="*60)
print("CHECK 4: deep-translator (Free Translation Fallback)")
print("="*60)
try:
    from deep_translator import GoogleTranslator
    hindi_result = GoogleTranslator(source='en', target='hi').translate(
        "Your HbA1c level is slightly elevated."
    )
    print(f"  EN → HI: {hindi_result}")
    if hindi_result and len(hindi_result) > 5:
        print(f"{PASS} deep-translator Hindi translation working")
        results.append(("deep-translator (HI)", "PASS", hindi_result[:60]))
    else:
        print(f"{WARN} Translation returned empty or short result")
        results.append(("deep-translator (HI)", "WARN", "Short result"))
except ImportError:
    print(f"{FAIL} deep-translator not installed")
    results.append(("deep-translator (HI)", "FAIL", "Not installed"))
except Exception as e:
    print(f"{WARN} deep-translator error: {e}")
    results.append(("deep-translator (HI)", "WARN", str(e)[:80]))

# ─── 5. pdf2image + pillow ────────────────────────────────────────────────────
print("\n" + "="*60)
print("CHECK 5: pdf2image + Pillow (PDF processing)")
print("="*60)
try:
    from PIL import Image
    import pdf2image
    print(f"{PASS} Pillow and pdf2image imported successfully")
    results.append(("pdf2image + Pillow", "PASS", "Imports OK"))
except ImportError as e:
    print(f"{WARN} {e} — install Poppler separately for PDF→image conversion")
    results.append(("pdf2image + Pillow", "WARN", str(e)))

# ─── 6. Redis Connection ─────────────────────────────────────────────────────
print("\n" + "="*60)
print("CHECK 6: Redis Connection")
print("="*60)
try:
    import redis
    from config import REDIS_URL
    r = redis.from_url(REDIS_URL, socket_connect_timeout=2)
    r.ping()
    r.set("medsimplify:test", "ok", ex=10)
    val = r.get("medsimplify:test")
    print(f"{PASS} Redis connected and responding → {val}")
    results.append(("Redis", "PASS", f"Connected @ {REDIS_URL}"))
except Exception as e:
    print(f"{WARN} Redis not available: {e}")
    print("  → Pipeline will run without caching (slower). Start Redis to enable caching.")
    results.append(("Redis", "WARN", "Not running — cache disabled"))

# ─── Summary ──────────────────────────────────────────────────────────────────
print("\n" + "="*60)
print("PHASE 1A — API VERIFICATION SUMMARY")
print("="*60)
all_ok = True
for name, status, detail in results:
    icon = "✅" if status == "PASS" else ("⚠️ " if status == "WARN" else "❌")
    print(f"  {icon} {name:30s} [{status}]  {detail[:50]}")
    if status == "FAIL":
        all_ok = False

print()
if all_ok:
    print("✅ ALL CHECKS PASSED — Ready to proceed to Phase 1B (Orchestrator)")
else:
    print("❌ SOME CHECKS FAILED — Fix FAIL items before proceeding.")
    print("   WARN items are non-blocking (fallbacks available).")
print("="*60)
