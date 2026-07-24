import random
import streamlit as st

# Page setup
st.set_page_config(
    page_title="숫자 맞추기 게임",
    page_icon="🎯",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS for polished aesthetic
st.markdown("""
    <style>
    .main-header {
        text-align: center;
        padding: 0.5rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }
    .sub-title {
        text-align: center;
        color: #6c757d;
        margin-bottom: 1.5rem;
    }
    </style>
""", unsafe_allow_html=True)

def init_game(reset_max_num=None):
    if reset_max_num is not None:
        st.session_state.max_num = reset_max_num
    
    if "max_num" not in st.session_state:
        st.session_state.max_num = 100
        
    st.session_state.target_number = random.randint(1, st.session_state.max_num)
    st.session_state.attempts = []
    st.session_state.game_over = False
    st.session_state.last_result = None

def main():
    # Session State Initialization
    if "best_score" not in st.session_state:
        st.session_state.best_score = float('inf')
        
    if "target_number" not in st.session_state:
        init_game()

    # Sidebar Controls
    with st.sidebar:
        st.header("⚙️ 게임 설정")
        
        # Max Number Input
        new_max_num = st.number_input(
            "최대 숫자 범위 (1~N)",
            min_value=5,
            max_value=10000,
            value=int(st.session_state.max_num),
            step=10,
            help="게임을 진행할 최대 숫자를 선택하세요."
        )
        
        if new_max_num != st.session_state.max_num:
            if st.button("범위 적용 & 새 게임"):
                init_game(reset_max_num=new_max_num)
                st.rerun()

        st.divider()

        # Best Score Display
        st.subheader("🏆 최고 기록")
        if st.session_state.best_score == float('inf'):
            st.info("아직 기록이 없습니다. 게임을 완료해보세요!")
        else:
            st.metric(label="최소 시도 횟수", value=f"{st.session_state.best_score}회")

        if st.button("🔄 새 게임 시작"):
            init_game()
            st.rerun()
            
        if st.button("🗑️ 최고 기록 리셋"):
            st.session_state.best_score = float('inf')
            init_game()
            st.toast("최고 기록이 리셋되었습니다!")
            st.rerun()

    # Main UI Header
    st.markdown("<h1 class='main-header'>🎯 숫자 맞추기 게임</h1>", unsafe_allow_html=True)
    st.markdown(f"<p class='sub-title'>1부터 <b>{st.session_state.max_num}</b> 사이의 비밀 숫자를 최소 시도로 맞춰보세요!</p>", unsafe_allow_html=True)

    # Game Status / Input Section
    if not st.session_state.game_over:
        with st.form(key="guess_form", clear_on_submit=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                guess = st.number_input(
                    f"숫자 입력 (1 ~ {st.session_state.max_num})",
                    min_value=1,
                    max_value=int(st.session_state.max_num),
                    value=1,
                    step=1,
                    key="guess_input"
                )
            with col2:
                st.write("")
                st.write("")
                submit_button = st.form_submit_button(label="제출 🎯", use_container_width=True)

        if submit_button:
            attempts_count = len(st.session_state.attempts) + 1
            if guess < st.session_state.target_number:
                st.session_state.attempts.append({"attempt": attempts_count, "guess": guess, "result": "📈 Up! (더 큽니다)"})
                st.session_state.last_result = ("UP", guess)
            elif guess > st.session_state.target_number:
                st.session_state.attempts.append({"attempt": attempts_count, "guess": guess, "result": "📉 Down! (더 작습니다)"})
                st.session_state.last_result = ("DOWN", guess)
            else:
                st.session_state.attempts.append({"attempt": attempts_count, "guess": guess, "result": "🎉 정답!"})
                st.session_state.game_over = True
                st.session_state.last_result = ("CORRECT", guess)
                
                # Check Best Score
                if attempts_count < st.session_state.best_score:
                    st.session_state.best_score = attempts_count
                    st.session_state.is_new_record = True
                else:
                    st.session_state.is_new_record = False

            st.rerun()

        # Display last result hint if available
        if st.session_state.last_result:
            res_type, last_guess = st.session_state.last_result
            if res_type == "UP":
                st.info(f"📈 **Up!** 입력하신 `{last_guess}`보다 더 큰 숫자입니다.")
            elif res_type == "DOWN":
                st.warning(f"📉 **Down!** 입력하신 `{last_guess}`보다 더 작은 숫자입니다.")

    else:
        # Game Over / Win Screen
        st.balloons()
        attempts_count = len(st.session_state.attempts)
        
        st.success(f"🎉 **정답입니다!** 비밀 숫자는 `{st.session_state.target_number}` 이었습니다.")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric(label="총 시도 횟수", value=f"{attempts_count}회")
        with col2:
            st.metric(label="현재 최고 기록", value=f"{st.session_state.best_score}회")
            
        if getattr(st.session_state, 'is_new_record', False):
            st.subheader("🌟 축하합니다! 새로운 최고 기록 달성!")

        if st.button("🚀 다음 게임 플레이", use_container_width=True, type="primary"):
            init_game()
            st.rerun()

    # History Display
    if st.session_state.attempts:
        st.divider()
        st.subheader("📋 시도 기록")
        
        # Display history in reverse order (newest first)
        for history in reversed(st.session_state.attempts):
            col_a, col_g, col_r = st.columns([1, 2, 3])
            col_a.write(f"**#{history['attempt']}회차**")
            col_g.write(f"입력: `{history['guess']}`")
            col_r.write(history['result'])

if __name__ == "__main__":
    main()
