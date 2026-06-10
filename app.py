import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Songo Pro", layout="centered")

# --- 1. LOGIQUE DU JEU EN PYTHON ---
if "board" not in st.session_state:
    st.session_state.board = [7] * 14  # 14 cases avec 7 graines
    st.session_state.scores = [0, 0]
    st.session_state.tour = 0          # 0 = J1 (bas), 1 = J2 (haut)
    st.session_state.message = "Le Joueur 1 commence !"

# Gestion des actions envoyées par l'interface en bois
query_params = st.query_params
if "action" in query_params:
    action = query_params["action"]
    
    if action == "reset":
        st.session_state.board = [7] * 14
        st.session_state.scores = [0, 0]
        st.session_state.tour = 0
        st.session_state.message = "Partie réinitialisée. Joueur 1 commence !"
    
    elif action == "play" and "pit" in query_params:
        pit = int(query_params["pit"])
        board = st.session_state.board
        tour = st.session_state.tour
        
        # Vérifications des règles du Songo
        if (tour == 0 and pit > 6) or (tour == 1 and pit < 7):
            st.session_state.message = "❌ Ce n'est pas votre camp !"
        elif board[pit] == 0:
            st.session_state.message = "❌ Cette case est vide !"
        else:
            # Distribution des graines
            seeds = board[pit]
            board[pit] = 0
            current = pit
            while seeds > 0:
                current = (current + 1) % 14
                if current == pit:
                    current = (current + 1) % 14
                board[current] += 1
                seeds -= 1
            
            # Captures (2, 3 ou 4 graines dans le camp adverse)
            captured = 0
            while True:
                in_adversary_camp = (tour == 0 and 7 <= current <= 13) or (tour == 1 and 0 <= current <= 6)
                if in_adversary_camp and (board[current] in [2, 3, 4]):
                    captured += board[current]
                    board[current] = 0
                    current = (current - 1 + 14) % 14
                else:
                    break
            
            st.session_state.scores[tour] += captured
            st.session_state.tour = 1 - tour
            st.session_state.message = f"Au tour du Joueur {st.session_state.tour + 1}"
            
    # Nettoyage de l'URL pour éviter les boucles et rechargement
    st.query_params.clear()
    st.rerun()

# --- 2. LE DESIGN EN BOIS (HTML/CSS intégré) ---
# Préparation des données pour le HTML
board_json = st.session_state.board
s0, s1 = st.session_state.scores[0], st.session_state.scores[1]
active_0 = "active" if st.session_state.tour == 0 else ""
active_1 = "active" if st.session_state.tour == 1 else ""

# Génération dynamique des trous du haut (13 à 7)
p2_html = ""
for i in range(13, 6, -1):
    disabled = "disabled" if st.session_state.tour == 0 else ""
    p2_html += f'<div class="pit {disabled}" onclick="sendMove({i})"><span class="seeds">{board_json[i]}</span></div>'

# Génération dynamique des trous du bas (0 à 6)
p1_html = ""
for i in range(0, 7):
    disabled = "disabled" if st.session_state.tour == 1 else ""
    p1_html += f'<div class="pit {disabled}" onclick="sendMove({i})"><span class="seeds">{board_json[i]}</span></div>'

html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ background-color: #2c1d11; font-family: 'Segoe UI', Arial, sans-serif; color: #fff; margin: 0; padding: 10px; display: flex; justify-content: center; }}
        .game-container {{ text-align: center; background: rgba(0, 0, 0, 0.4); padding: 20px; border-radius: 20px; width: 100%; max-width: 650px; }}
        h1 {{ color: #d4a373; margin: 0 0 10px 0; font-size: 2rem; }}
        .scoreboard {{ display: flex; justify-content: space-between; margin-bottom: 15px; }}
        .score {{ background: #4a3728; padding: 10px 20px; border-radius: 8px; border: 2px solid transparent; font-size: 1rem; }}
        .score.active {{ border-color: #d4a373; box-shadow: 0 0 15px #d4a373; }}
        .score span {{ font-weight: bold; color: #ffb703; }}
        .status {{ font-size: 1.1rem; color: #e6ccb2; margin-bottom: 15px; font-weight: bold; }}
        .board {{ background: #654321; border: 10px solid #3d2511; border-radius: 25px; padding: 20px; display: flex; flex-direction: column; gap: 20px; box-shadow: inset 0 0 20px rgba(0,0,0,0.9); }}
        .row {{ display: flex; justify-content: center; gap: 12px; }}
        .pit {{ width: 62px; height: 62px; background: #231408; border-radius: 50%; display: flex; justify-content: center; align-items: center; cursor: pointer; box-shadow: inset 0 6px 10px rgba(0,0,0,0.9), 0 2px 3px rgba(255,255,255,0.1); transition: all 0.2s ease; }}
        .pit:hover:not(.disabled) {{ background: #3a220f; transform: scale(1.08); }}
        .pit.disabled {{ cursor: not-allowed; opacity: 0.4; pointer-events: none; }}
        .seeds {{ color: #ffb703; font-size: 1.4rem; font-weight: bold; text-shadow: 2px 2px 4px rgba(0,0,0,0.8); }}
        .reset-btn {{ margin-top: 15px; background-color: #b07d62; color: white; border: none; padding: 10px 20px; font-size: 0.9rem; font-weight: bold; border-radius: 5px; cursor: pointer; transition: background 0.2s; }}
        .reset-btn:hover {{ background-color: #d4a373; }}
    </style>
</head>
<body>
    <div class="game-container">
        <h1>🎴 Songo Master</h1>
        <div class="scoreboard">
            <div class="score {active_1}">Joueur 2 (Haut) : <span>{s1}</span></div>
            <div class="score {active_0}">Joueur 1 (Bas) : <span>{s0}</span></div>
        </div>
        <div class="status">{st.session_state.message}</div>
        <div class="board">
            <div class="row">{p2_html}</div>
            <div class="row">{p1_html}</div>
        </div>
        <button class="reset-btn" onclick="resetGame()">Réinitialiser le jeu</button>
    </div>

    <script>
        // Fonction pour envoyer l'action à Streamlit en rechargeant proprement la page parente
        function sendMove(pitIndex) {{
            window.parent.postMessage({{type: 'streamlit:setComponentValue', value: pitIndex}}, '*');
            const url = new URL(window.parent.location.href);
            url.searchParams.set('action', 'play');
            url.searchParams.set('pit', pitIndex);
            window.parent.location.href = url.href;
        }}
        function resetGame() {{
            const url = new URL(window.parent.location.href);
            url.searchParams.set('action', 'reset');
            window.parent.location.href = url.href;
        }}
    </script>
</body>
</html>
"""

# Injection du composant bois dans la page Streamlit
components.html(html_content, height=460, scrolling=False)