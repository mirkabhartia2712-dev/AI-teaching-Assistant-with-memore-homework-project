from openai import generate_response
import re
import streamlit as st

def looks_incomplete(text: str) -> bool:
    if not text or len(text.strip()) < 10:
        return True
    t = text.strip()
    if t.endswith(("**", "*", "-", ":", ",", "(", "{", "[")):
        return True
    if re.search(r"\d+\.\.s*\*\*$", t):
        return True
    if re.search(r"[.!?]\s*$", t):
        return True
    return False

def complete_answer(question: str, role: str, max_rounds: int = 2) -> str:
    base_prompt = (
        f"You are a {role}. Please answer the following question: {question}\n\n"
        "Answer clearly in numbered points."
        "Do not cut sentences. Finish each point fully. \n\n"
        f"Question: {question}"
    )
    try:
        ans = generate_response(base_prompt, temperature=0.3, max_tokens=1024)
        rounds = 0
        while rounds < max_rounds and looks_incomplete(ans):
            cont_prompt = (
                "Continue EXACTLY from where you stopped. "
                " Do NOT repeat earlier text."
                "finish the incomplete point and complete the answer.\n\n"
                f"Question: {question}\n\n"
                f"Answer so far:\n{ans}\n\nContinue:"
            )
            more = generate_response(cont_prompt, temperature=0.3, max_tokens=1024)
            if not more or more.strip() in ans:
                break
            ans = (ans.rstrip() + "\n" + more.lstrip()).strip()
            rounds += 1
        return ans
    except Exception as e:
        return f"An error occurred: {str(e)}"

def main():
    st.title("AI Teaching Assistant")
    st.write("Welcome! You can ask me anything about various subjects, and I'll provide an answer.🤠🪅")

    # Initialize conversation memory
    if "conversation" not in st.session_state:
        st.session_state.conversation = []

    # Role-based prompting dropdown
    role = st.selectbox("Select AI Role:", ["Teacher", "Expert", "Friendly Helper"])

    user_input = st.text_input("Enter your question here:")

    if user_input:
        st.write(f"**Your question:** {user_input}")
        response = complete_answer(user_input, role)

        # Append to conversation history
        st.session_state.conversation.append({"question": user_input, "answer": response})

        st.markdown(response)
    else:
        st.info("Please enter a question")

    # Display conversation history
    if st.session_state.conversation:
        st.subheader("Conversation History")
        for i, entry in enumerate(st.session_state.conversation, 1):
            st.markdown(f"**Q{i} (You):** {entry['question']}")
            st.markdown(f"**A{i} (AI):** {entry['answer']}")
            st.divider()

        # Clear history button
        if st.button("Clear Conversation History"):
            st.session_state.conversation = []
            st.rerun()

if __name__ == "__main__":
    main()