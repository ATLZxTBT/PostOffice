from datetime import datetime
from email.message import EmailMessage
import os
import re
import smtplib
import streamlit as st

USERS = {
    "Felipe": "skywalkerfelipe0@gmail.com",
    "Fabianna": "fabiannanazaoliveira@gmail.com"
}

st.set_page_config(page_title="HolyPostOffice", layout="centered")
st.title("Post Office")

TEXT_FILES = "LettersHistory"
os.makedirs(TEXT_FILES, exist_ok=True)

user_names = list(USERS.keys())
USER1 = st.selectbox("De:", user_names, index=0)
USER2 = st.selectbox("Para:", user_names, index=1)

USER1EMAIL = USERS[USER1]
USER2EMAIL = USERS[USER2]

Title = st.text_input("Título")
Content = st.text_area("Escreva a sua carta aqui: ", height=350)

def cleanfilename(name: str) -> str:
    cleaned = re.sub(r'[\\/*?:"<>|]+', "", name).strip()
    return cleaned or "carta"

if st.button("Enviar", type="primary"):
    if not Title.strip() or not Content.strip():
        st.warning("Fill all blank spaces!")
    elif USER1EMAIL == USER2EMAIL:
        st.warning("O remetente e o destinatário não podem ser iguais!")
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        SafeTitle = f"{timestamp}_{cleanfilename(Title)}.txt"
        FullPath = os.path.join(TEXT_FILES, SafeTitle)
        with open(FullPath, "w", encoding="utf-8") as file:
            file.write(f"De: {USER1}\nPara: {USER2}\nTítulo: {Title}\n\n{Content}")
        sender_auth = st.secrets["SMTP_USER"]
        app_password = st.secrets["SMTP_APP_PASSWORD"]

        msg = EmailMessage()
        msg["Subject"] = (f"Nova carta de {USER1}: {Title.strip()}")
        msg["From"] = f"{USER1} via Post Office <{sender_auth}>"
        msg["reply-to"] = USER1EMAIL
        msg["To"] = USER2EMAIL
        msg.set_content(f"De: {USER1}\nPara: {USER2}\n\n{Content}")
        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(sender_auth, app_password)
                server.send_message(msg)
            st.write("Enviado com sucesso!")
        except Exception as e:
            st.warning("Ocorreu um erro ao enviar!")
st.write("Versão: 0.0.1/29.12.16")
