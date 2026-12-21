# Deploy to Streamlit Community Cloud (free)

The app builds its own index the first time it starts, so there is nothing to upload besides the code.

## 1. Put the code on GitHub

The new version must be on the `main` branch:

```bash
git switch main
git merge rag-upgrade
git push origin main
```

Open the **Actions** tab of the repo on GitHub and wait for the green tick.

## 2. Create the app

1. Open https://share.streamlit.io and sign in with GitHub.
2. Click **Create app**, then choose to deploy from GitHub.
3. Fill in:
   - **Repository:** `prat2411/RAG_KNOWLEDGE_WORKER`
   - **Branch:** `main`
   - **Main file path:** `frontend/app.py`
   - **App URL:** pick a short name
4. Click **Advanced settings**:
   - **Python version:** 3.11 or 3.12
   - **Secrets:** paste this line with your real key, including the quotes:
     ```toml
     GROQ_API_KEY = "gsk_your_key"
     ```
5. Click **Save**, then **Deploy**.

Installing takes a few minutes. The first visit then downloads the 65 MB model and builds the index, which takes another minute or more.

Already have this app on Streamlit Cloud? Do not create it again. Open its **Settings > Secrets**, check the key, then choose **Reboot app**.

## 3. Check it

- Ask "How many days of annual leave do employees get?" The answer should be 24, citing `leave_policy.docx`.
- Ask "How do I bake bread?" The answer should be "I don't know based on the documents."
- Copy the link into `README.md`.

## Good to know

- The app sleeps when nobody uses it. The next visitor wakes it up, and it may rebuild the index.
- Uploaded files disappear when the app restarts, because the free server does not keep files.
- Never commit `.env`. If a key leaks, delete it at https://console.groq.com/keys and create a new one.

## If something goes wrong

Click **Manage app** (bottom right) to see the logs.

| Problem | Fix |
|---|---|
| "No Groq API key found" | Add `GROQ_API_KEY` under **Settings > Secrets**, then reboot |
| "Groq did not accept this API key" | The key is wrong or deleted. Create a new one |
| "The AI service is busy" | You reached the free limit. Wait a minute |
| "The AI service had a problem" | Look in the logs. If the model was retired, set `GROQ_MODEL` in the secrets to a current one |
