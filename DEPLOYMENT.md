# Deploy online

This is a Streamlit app, so publish the source in a GitHub repository and deploy the running app with Streamlit Community Cloud (GitHub Pages serves static sites and will not run this Python app).

1. Push the complete project folder to a GitHub repository; keep `app.py` and `requirements.txt` at the repository root.
2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with the GitHub account that can access the repository.
3. Choose **Create app**, select the repository and `main` branch, and set the app file to `app.py`.
4. Deploy, then share the generated `*.streamlit.app` address.

The app reads its university logo from `assets/`; keep that directory in the repository.
