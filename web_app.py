import streamlit as st
import random
import data
from gtts import gTTS
import io
# 设置网页标题和图标
st.set_page_config(page_title="千字文小课堂", page_icon="📖", layout="centered")

# 自定义一些网页样式（让字变大，按钮变圆角）
st.markdown("""
<style>
    .big-font { font-size:60px !important; text-align: center; font-weight: bold; }
    .note-font { font-size:24px !important; text-align: center; color: gray; }
    .stButton>button { width: 100%; font-size: 20px; height: 60px; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

st.title("📖 千字文小课堂")

# 初始化网页的状态变量
if "index" not in st.session_state:
    st.session_state.index = 0
if "mode" not in st.session_state:
    st.session_state.mode = "learn"  # 默认学习模式
if "quiz_options" not in st.session_state:
    st.session_state.quiz_options = []
if "quiz_correct" not in st.session_state:
    st.session_state.quiz_correct = ""

# ================= 学习模式 =================
if st.session_state.mode == "learn":
    # 显示当前句子（带拼音）
    if hasattr(data, 'PINYIN') and st.session_state.index < len(data.PINYIN):
        st.markdown(
            f'<div style="text-align: center; color: #888; font-size: 24px; margin-bottom: -20px;">{data.PINYIN[st.session_state.index]}</div>',
            unsafe_allow_html=True)

    st.markdown(f'<div class="big-font">{data.TEXT[st.session_state.index]}</div>', unsafe_allow_html=True)
    st.write("")  # 空行

    # 按钮区域（加入了朗读按钮）
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("🔊 朗读"):
            # 获取当前的汉字
            text_to_read = data.TEXT[st.session_state.index]
            # 生成语音
            tts = gTTS(text=text_to_read, lang='zh-cn')
            # 保存到内存中
            audio_bytes = io.BytesIO()
            tts.write_to_fp(audio_bytes)
            # 播放
            st.audio(audio_bytes, format='audio/mp3', autoplay=True)
    with col2:
        if st.button("👀 看释义"):
            note = data.NOTES[st.session_state.index]
            st.markdown(f'<div class="note-font">{note}</div>', unsafe_allow_html=True)
    with col3:
        if st.button("⬅️ 上一句"):
            if st.session_state.index > 0:
                st.session_state.index -= 1
                st.rerun()
    with col4:
        if st.button("下一句 ➡️"):
            if st.session_state.index < len(data.TEXT) - 1:
                st.session_state.index += 1
                st.rerun()

    st.divider()

    # 切换到挑战模式
    if st.button("🎯 开始背诵挑战", type="primary"):
        st.session_state.mode = "quiz"
        st.rerun()

# ================= 挑战模式 =================
elif st.session_state.mode == "quiz":
    st.subheader("看释义，选原文")

    # 如果还没生成题目，就随机生成
    if not st.session_state.quiz_options:
        idx = random.randrange(len(data.TEXT))
        correct = data.TEXT[idx]
        st.session_state.quiz_correct = correct

        # 生成选项
        options = [correct]
        while len(options) < 4:
            wrong = data.TEXT[random.randrange(len(data.TEXT))]
            if wrong not in options:
                options.append(wrong)
        random.shuffle(options)
        st.session_state.quiz_options = options
        st.session_state.current_note = data.NOTES[idx]

    # 显示释义
    st.info(f"释义：{st.session_state.current_note}")
    st.write("")

    # 显示 4 个选项按钮（改成了 2x2 网格排列）
    col1, col2 = st.columns(2)
    for i, opt in enumerate(st.session_state.quiz_options):
        # 决定放在左边还是右边
        target_col = col1 if i % 2 == 0 else col2

        with target_col:
            if st.button(opt, key=opt):  # 加上 key 防止按钮混淆
                if opt == st.session_state.quiz_correct:
                    st.success("✅ 答对啦！太棒了！")
                    st.balloons()  # 撒花特效
                else:
                    st.error(f"❌ 错啦，正确答案是：{st.session_state.quiz_correct}")

                # 清空选项，这样、刚才的按钮就会消失
                st.session_state.quiz_options = []

    st.divider()
    if st.button("➡️ 下一题", type="primary"):
        st.session_state.quiz_options = []
        st.rerun()

    if st.button("🔙 退出挑战，回到学习"):
        st.session_state.mode = "learn"
        st.session_state.quiz_options = []
        st.rerun()
