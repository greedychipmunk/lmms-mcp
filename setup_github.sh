#!/bin/bash
# Setup script to create GitHub repository and push code

set -e

echo "=== LMMS MCP Server - GitHub Setup ==="
echo ""

# Check if gh is installed
if ! command -v gh &> /dev/null; then
    echo "Installing GitHub CLI..."
    sudo apt-get update -qq
    sudo apt-get install -y gh
fi

# Check authentication
if ! gh auth status &> /dev/null; then
    echo ""
    echo "GitHub CLI is not authenticated."
    echo "Please run: gh auth login"
    echo ""
    echo "Or provide a GitHub token:"
    echo "  export GH_TOKEN=your_token"
    echo "  echo \$GH_TOKEN | gh auth login --with-token"
    echo ""
    exit 1
fi

echo "✓ GitHub CLI authenticated"
echo ""

# Create repository
REPO_NAME="lmms-mcp"
echo "Creating private repository: $REPO_NAME"
gh repo create "$REPO_NAME" --private --description="MCP server exposing LMMS music creation features" || {
    echo "Repository might already exist, continuing..."
}

# Add remote
echo "Adding git remote..."
git remote remove origin 2>/dev/null || true
git remote add origin "git@github.com:$(gh api user --jq .login)/$REPO_NAME.git"

# Rename branch to main
echo "Setting branch to main..."
git branch -M main

# Push
echo "Pushing code to GitHub..."
git push -u origin main

echo ""
echo "✓ Repository created and code pushed!"
echo "  View at: https://github.com/$(gh api user --jq .login)/$REPO_NAME"
