# Setup Instructions

## Prerequisites

1. **Python 3.7+** installed on your system
2. **Asana account** with API access
3. **Git** (optional, for version control)

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure Asana API

### Get Personal Access Token (PAT)

**Step-by-step guide:**

1. **Log into Asana**: 
   - Go to [app.asana.com](https://app.asana.com) and sign in

2. **Navigate to Developer Settings**: 
   - Click on your profile picture in the top-right corner
   - Select "My Profile Settings" from the dropdown
   - Click on "Apps" in the left sidebar
   - Click "Manage Developer Apps"

3. **Create Personal Access Token**:
   - Click "Create new token" or "Create token"
   - Give it a descriptive name (e.g., "Data Export Script")
   - Copy the generated token immediately (you won't see it again!)
   - Click "Create token"

4. **Important**: Save the token securely - you cannot retrieve it later if lost

### Create Environment File

1. **Create `.env` file** in the project root
2. **Add your token**:
   ```
   ASANA_PAT=1/1234567890:abcdef1234567890abcdef1234567890
   PROJECT_ID=1206601659692567
   ```

**Alternative method**: Copy `env_template.txt` to `.env` and replace the placeholder values.

## Step 3: Find Your Project ID

Run the project finder script:

```bash
python scripts/get_project_id.py
```

This will show you all available projects with their IDs. Copy the Project ID you want to use.

## Step 4: Export Task GIDs

Run the export script:

```bash
python scripts/asana_export.py
```

This will export all task GIDs from your specified project to `data/task_gids.csv`.

## Output Files

After running the export script, you'll find:

- `data/task_gids.csv` - Contains all task GIDs and basic information

## Troubleshooting

### Common Issues

1. **"ASANA_PAT not found"**
   - Make sure you created a `.env` file in the project root
   - Check that your token is correctly formatted (no extra spaces)

2. **"API Error"**
   - Verify your Personal Access Token is valid and not expired
   - Check if the project ID exists and you have access to it

3. **"No tasks found"**
   - Verify the project ID is correct
   - Check if you have access to the project
   - Make sure the project has tasks

4. **"Permission denied"**
   - Your PAT might not have the right permissions
   - Try creating a new PAT with full access

### Getting Help

- Check the main README.md for project overview
- Review script comments for detailed explanations
- Verify your Asana project structure and permissions