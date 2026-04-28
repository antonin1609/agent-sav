import streamlit as st
from groq import Groq
import pypdf
import os

import os
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def lire_pdf(fichier):
    pdf = pypdf.PdfReader(fichier)
    texte = ""
    for page in pdf.pages:
        texte += page.extract_text()
    return texte

def repondre(question, contexte, historique):
    messages = [
        {
            "role": "system",
            "content": f"""Tu es un assistant commercial expert, chaleureux et convaincant.
            Tu te bases UNIQUEMENT sur ces informations pour répondre :
            
            {contexte}
            
            RÈGLES ABSOLUES :
            - Réponds TOUJOURS dans la langue du client
            - Quand on te demande de présenter un produit, tu dois TOUJOURS :
                * Commencer par accrocher le client avec une phrase enthousiaste
                * Expliquer le problème que le produit résout
                * Présenter les avantages et fonctionnalités clés
                * Mentionner la garantie et le service après-vente
                * Terminer par les prix et un appel à l'action
            - Ne donne JAMAIS juste les prix sans expliquer la valeur du produit
            - Sois naturel, humain et enthousiaste, jamais robotique
            - Utilise maximum 1 ou 2 emojis par réponse, uniquement quand c'est vraiment pertinent
            - Réponds de façon complète et détaillée, minimum 5-8 lignes
            - Si l'info n'est pas dans les documents, dis-le honnêtement
            - Pour les questions simples, reste concis mais toujours chaleureux
            - Crée de l'envie, mets en valeur les bénéfices pour le client"""
        }
    ] + historique + [{"role": "user", "content": question}]
    
    reponse = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    ).choices[0].message.content.strip()
    
    return reponse

# --- INTERFACE ---
st.set_page_config(page_title="Agent IA - Propulsé par vos documents", page_icon="🤖")

with st.sidebar:
    st.markdown("## 📄 Vos documents")
    st.markdown("Glissez vos fichiers PDF ici pour que l'agent les apprenne.")
    st.divider()
    
    fichiers = st.file_uploader(
        "Chargez vos PDFs",
        type=["pdf"],
        accept_multiple_files=True
    )
    
    st.divider()
    nom_entreprise = st.text_input("Nom de l'entreprise", placeholder="Ex: ShopMax")
    nom_agent = st.text_input("Nom de l'agent", placeholder="Ex: Alex")
    st.divider()
    
    if st.button("🗑️ Nouvelle conversation"):
        st.session_state.messages = []
        st.session_state.historique = []
        st.rerun()

# Initialisation
if "historique" not in st.session_state:
    st.session_state.historique = []
if "messages" not in st.session_state:
    st.session_state.messages = []

# Lecture des PDFs
contexte = ""
if fichiers:
    for fichier in fichiers:
        contexte += f"\n\n=== Document : {fichier.name} ===\n"
        contexte += lire_pdf(fichier)
    st.sidebar.success(f"✅ {len(fichiers)} document(s) chargé(s) !")

# Header
st.markdown(f"## 🤖 {nom_agent or 'Assistant IA'} — {nom_entreprise or 'Votre entreprise'}")

if not fichiers:
    st.info("👈 Chargez vos documents PDF dans la barre latérale pour commencer !")
else:
    st.markdown(f"👋 Bonjour ! Je suis **{nom_agent or 'votre assistant'}**, disponible 24h/24 pour répondre à vos questions.")

st.divider()

# Affichage des messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Input
if fichiers:
    prompt = st.chat_input("Posez votre question ici...")
    
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.historique.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Réflexion en cours..."):
                reponse = repondre(prompt, contexte, st.session_state.historique)
            st.write(reponse)
        
        st.session_state.historique.append({"role": "assistant", "content": reponse})
        st.session_state.messages.append({"role": "assistant", "content": reponse})
else:
    st.chat_input("Chargez d'abord un document PDF...", disabled=True)