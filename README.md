# Asana Task GID Exporter

A simple Python project to export task GIDs (Global IDs) from Asana projects.

## Project Structure

```
scrapping_data_from_asana/
├── .gitignore                 # Git ignore file
├── README.md                  # This file
├── requirements.txt           # Python dependencies
├── env_template.txt          # Environment variables template
├── .env                      # Your environment file (create this)
│
├── scripts/                   # Python scripts
│   ├── get_project_id.py     # Find Asana project IDs
│   └── asana_export.py       # Export task GIDs
│
├── data/                     # Output data files
│   └── task_gids.csv         # Exported task data
│
└── docs/                     # Documentation
    └── setup_instructions.md
```

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Get Asana Personal Access Token (PAT)**
   
   **Step-by-step guide:**
   
   a. **Log into Asana**: Go to [app.asana.com](https://app.asana.com) and sign in
   
   b. **Navigate to Developer Settings**: 
      - Click on your profile picture in the top-right corner
      - Select "My Profile Settings" from the dropdown
      - Click on "Apps" in the left sidebar
      - Click "Manage Developer Apps"
   
   c. **Create Personal Access Token**:
      - Click "Create new token" or "Create token"
      - Give it a descriptive name (e.g., "Data Export Script")
      - Copy the generated token immediately (you won't see it again!)
      - Click "Create token"
   
   d. **Important**: Save the token securely - you cannot retrieve it later if lost

3. **Configure Environment**
   - Copy `env_template.txt` to `.env`
   - Replace `your_asana_personal_access_token_here` with your actual PAT
   - Example:
     ```
     ASANA_PAT=1/1234567890:abcdef1234567890abcdef1234567890
     PROJECT_ID=1206601659692567
     ```

4. **Find Your Project ID**
   ```bash
   python scripts/get_project_id.py
   ```

5. **Export Task GIDs**
   ```bash
   python scripts/asana_export.py
   ```

## Scripts

### `get_project_id.py`
- Lists all your Asana projects
- Shows Project IDs and names
- Helps you find the correct Project ID to use

### `asana_export.py`
- Exports all tasks from a specific project
- Gets task GIDs, names, completion status, and timestamps
- Saves data to `data/task_gids.csv`

## Output

The script creates `data/task_gids.csv` with columns:
- `task_number` - Sequential number
- `gid` - Asana Global ID (unique identifier)
- `name` - Task name
- `completed` - True/False completion status
- `created_at` - Creation timestamp
- `modified_at` - Last modification timestamp

## Requirements

- Python 3.7+
- Asana Personal Access Token
- Required packages: `asana`, `pandas`, `python-dotenv`

## Troubleshooting

### Common Issues

1. **"ASANA_PAT not found"**
   - Make sure you created a `.env` file
   - Check that your token is correctly formatted

2. **"API Error"**
   - Verify your Personal Access Token is valid
   - Check if the project ID exists

3. **"No tasks found"**
   - Verify the project ID is correct
   - Check if you have access to the project

For detailed setup instructions, see `docs/setup_instructions.md`.