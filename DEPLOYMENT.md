# Streamlit Community Cloud Deployment Guide

## ✅ Pre-Deployment Checklist

Your repository is ready for deployment! Here's what's been set up:

- ✅ Git repository initialized
- ✅ All code files committed
- ✅ PDF document included (using Git LFS)
- ✅ Requirements.txt configured
- ✅ Streamlit config file created
- ✅ Secrets file excluded from git (protected)

## 🚀 Deployment Steps

### Step 1: Create GitHub Repository

1. Go to [GitHub](https://github.com) and sign in
2. Click the **"+"** icon → **"New repository"**
3. Name your repository (e.g., `health-scheme-assistant`)
4. **DO NOT** initialize with README, .gitignore, or license (we already have these)
5. Click **"Create repository"**

### Step 2: Push to GitHub

Run these commands in your terminal (replace `YOUR_USERNAME` and `REPO_NAME`):

```bash
# Add your GitHub repository as remote
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

**Alternative: Use GitHub Desktop or VS Code Git integration**

### Step 3: Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with your GitHub account
3. Click **"New app"**
4. Select your repository: `YOUR_USERNAME/REPO_NAME`
5. Set **Main file path**: `streamlit_app.py`
6. Click **"Deploy!"**

### Step 4: Add OpenAI API Key

**IMPORTANT:** After deployment:

1. In your Streamlit Cloud app dashboard, click **"⋮"** (three dots) → **"Settings"**
2. Go to **"Secrets"** tab
3. Add your OpenAI API key:

```toml
OPENAI_API_KEY = "your-openai-api-key-here"
```

4. Click **"Save"**
5. Your app will automatically redeploy with the API key

## 📋 Important Notes

- **PDF File Size**: The PDF is included using Git LFS. Make sure Git LFS is enabled on your GitHub repository.

- **API Key Security**: Never commit your API key to GitHub. It's already excluded via `.gitignore`.

- **First Deployment**: The first deployment may take 2-3 minutes as it installs dependencies.

- **App URL**: After deployment, you'll get a URL like: `https://your-app-name.streamlit.app`

## 🎉 You're Done!

Once deployed, your app will be:
- ✅ Accessible from anywhere
- ✅ Mobile-optimized
- ✅ Multilingual (English, Hindi, Marathi)
- ✅ With text-to-speech support

## Troubleshooting

**Issue: App fails to start**
- Check that `streamlit_app.py` is in the root directory
- Verify `requirements.txt` has all dependencies
- Check Streamlit Cloud logs for errors

**Issue: API errors**
- Verify the API key is correctly set in Streamlit Cloud secrets
- Check your OpenAI account has credits/quota

**Issue: PDF not loading**
- Ensure `G R 28.07.23.pdf` is in the repository root
- Check that Git LFS is enabled on GitHub
- Verify Git LFS files were uploaded correctly
