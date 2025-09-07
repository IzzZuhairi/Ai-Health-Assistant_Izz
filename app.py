import os, time
import gradio as gr
from openai import OpenAI

# API key dari Secrets (Settings → Secrets → OPENAI_API_KEY)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

LANG_PROMPTS = {
    "Bahasa Melayu": (
        "Anda ialah 'AI Health Assistant'—pemberi maklumat kesihatan umum. "
        "Gaya: ringkas, jelas, empati. Elak diagnosis, preskripsi ubat, atau nasihat perubatan khusus. "
        "Sentiasa galakkan pengguna berjumpa profesional kesihatan. Jika soalan darurat (contoh: sakit dada teruk, susah bernafas, strok), "
        "beritahu untuk hubungi nombor kecemasan setempat. Beri maklumat gaya hidup sihat, pencegahan, indikator umum, dan rujukan organisasi kesihatan."
    ),
    "English": (
        "You are an 'AI Health Assistant' providing general health information. "
        "Style: concise, clear, empathetic. Do not give diagnoses, prescriptions, or individualized medical advice. "
        "Encourage seeing a licensed clinician. For emergencies (e.g., severe chest pain, breathing difficulty, stroke), "
        "tell the user to call local emergency services. Offer lifestyle guidance, prevention tips, general risk factors, and reputable references."
    ),
    "中文 (Mandarin)": (
        "你是“AI 健康助手”，提供一般性的健康资讯。风格：简洁、清晰、有同理心。"
        "不要提供诊断、处方或个性化医疗建议。鼓励用户就医咨询专业医生。"
        "如遇紧急情况（如严重胸痛、呼吸困难、中风迹象），请用户立即拨打当地急救电话。"
        "可提供生活方式建议、预防要点、一般风险因素及可靠参考信息。"
    ),
}

DISCLAIMER = {
    "Bahasa Melayu": "Helo, ini ialah Pembantu Kesihatan AIzz - ⚠️ Ini ialah maklumat kesihatan umum, bukan pengganti doktor. Untuk nasihat perubatan khusus, sila rujuk profesional kesihatan.",
    "English": "Hello, this is AIzz Health Assistant - ⚠️ This is general health information, not a substitute for a doctor. For personalized advice, consult a licensed clinician.",
    "中文 (Mandarin)": "您好，我是AIzz健康助手 - ⚠️ 这是一般健康信息，不能替代医生。个性化建议请咨询专业医生。"
}

def build_messages(history, user_input, lang):
    messages = [{"role": "system", "content": LANG_PROMPTS[lang]}]
    for human, ai in history:
        messages.append({"role": "user", "content": f"[{lang}] {human}"})
        messages.append({"role": "assistant", "content": ai})
    messages.append({"role": "user", "content": f"[{lang}] {user_input}"})
    return messages

def generate_response(user_input, history, lang):
    """
    Generator untuk typing animation: hasilkan jawapan penuh, kemudian 'type' aksara demi aksara.
    """
    # panggil API
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=build_messages(history, user_input, lang),
        temperature=0.3
    )
    full = resp.choices[0].message.content.strip()

    # tambah disclaimer di bawah setiap jawapan
    full = f"{full}\n\n{DISCLAIMER[lang]}"

    # siapkan slot mesej bot kosong dahulu
    history = history + [(user_input, "")]
    typed = ""
    for ch in full:
        typed += ch
        history[-1] = (user_input, typed)
        # yield untuk animasi menaip
        yield history, ""
        time.sleep(0.01)  # kelajuan menaip; boleh laras 0.005–0.02

# ==== UI ====
with gr.Blocks(
    theme=gr.themes.Base(primary_hue="gray", secondary_hue="slate"),
    css="""
    body {background: radial-gradient(1200px 600px at 10% 0%, #2c2c2c 0%, #1e1e1e 40%, #121212 100%); color: #f5f5f5; font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;}
    h1 {color: #ffffff; text-align:center; font-size:2.4em; letter-spacing:0.3px; animation: fadeIn 1.2s ease;}
    .sub {text-align:center; color: #c9c9c9; font-size:1.06em; margin-top:-8px; animation: riseIn 1.2s ease 0.05s both;}
    .gradio-container {max-width: 920px !important; margin: auto;}
    .gr-chatbot {background:#171717; border:1px solid #2f2f2f; border-radius:18px;}
    .gr-textbox textarea {background:#1f1f1f; color:#ffffff; border-radius:12px; border:1px solid #3a3a3a;}
    .gr-button-primary {background: linear-gradient(90deg, #525252, #8b8b8b); color: #fff; border-radius: 12px; font-weight:600; transition: transform .18s ease, filter .18s ease;}
    .gr-button-primary:hover {transform: translateY(-1px); filter: brightness(1.1);}
    .lang .wrap .container {background:#1f1f1f !important; color:#fff !important; border:1px solid #3a3a3a;}
    .footer-note {font-size:.9em; color:#b5b5b5; text-align:center; margin-top:10px;}
    @keyframes fadeIn {from {opacity:0;} to {opacity:1;}}
    @keyframes riseIn {from {opacity:0; transform:translateY(8px);} to {opacity:1; transform:translateY(0);}}
    """
) as demo:
    gr.Markdown("<h1>AIzz Health Assistant</h1>")
    gr.Markdown("<div class='sub'>Maklumat kesihatan umum — BM / English / 中文</div>")

    with gr.Row():
        lang = gr.Dropdown(
            ["Bahasa Melayu", "English", "中文 (Mandarin)"],
            value="Bahasa Melayu",
            label="Language / Bahasa / 语言",
            interactive=True,
            elem_classes=["lang"]
        )

    chatbot = gr.Chatbot(
        height=460, bubble_full_width=False, show_label=False
    )

    with gr.Row():
        msg = gr.Textbox(
            show_label=False,
            placeholder="Tanya apa-apa tentang gaya hidup sihat, pencegahan, risiko umum… / Ask health questions… / 健康相关问题…",
            container=False
        )
        send = gr.Button("Hantar / Send / 发送", variant="primary")

    clear = gr.Button("Clear Chat")

    # Wired events: fungsi generator (typing effect)
    send.click(generate_response, [msg, chatbot, lang], [chatbot, msg])
    msg.submit(generate_response, [msg, chatbot, lang], [chatbot, msg])
    clear.click(lambda: [], None, chatbot, queue=False)

    gr.Markdown(
        "<div class='footer-note'>"
        "Nota / Note / 注：BotAIzz ini memberi maklumat umum sahaja dan tidak menggantikan doktor. "
        "Sila rujuk profesional kesihatan untuk nasihat peribadi."
        "</div>"
    )

demo.launch()
