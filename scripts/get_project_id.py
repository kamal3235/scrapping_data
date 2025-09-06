import asana
import os
from asana.rest import ApiException
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# 🔹 Use your Asana Personal Access Token
ASANA_PAT = os.getenv("ASANA_PAT")

def main():
    """Get all project IDs from Asana"""
    
    if not ASANA_PAT:
        print("❌ Error: ASANA_PAT not found in .env file")
        print("Please add your Asana Personal Access Token to .env file")
        return
    
    try:
        # Configure the Asana client
        configuration = asana.Configuration()
        configuration.access_token = ASANA_PAT
        api_client = asana.ApiClient(configuration)
        
        # Create API instances
        projects_api = asana.ProjectsApi(api_client)
        users_api = asana.UsersApi(api_client)
        
        print("Fetching user info...")
        
        # Get current user to find workspace
        user = users_api.get_user('me', {'opt_fields': ['gid', 'name', 'workspaces']})
        workspaces = user.get('workspaces', [])
        
        if not workspaces:
            print("❌ No workspaces found for this user")
            return None
        
        workspace_id = workspaces[0]['gid']  # Use first workspace
        print(f"Using workspace: {workspaces[0].get('name', 'Unknown')} (ID: {workspace_id})")
        
        print("Fetching all projects...")
        
        # Get all projects from the workspace
        projects = list(projects_api.get_projects({
            'opt_fields': ['gid', 'name', 'archived'],
            'workspace': workspace_id
        }))
        
        print(f"Found {len(projects)} projects")
        print()
        
        # Display projects
        print("=== AVAILABLE PROJECTS ===")
        print(f"{'#':<3} {'Project Name':<40} {'Project ID':<20} {'Status'}")
        print("-" * 70)
        
        for i, project in enumerate(projects, 1):
            name = project.get('name', 'Unknown')[:37] + "..." if len(project.get('name', '')) > 40 else project.get('name', 'Unknown')
            gid = project.get('gid', 'N/A')
            archived = "Archived" if project.get('archived', False) else "Active"
            
            print(f"{i:<3} {name:<40} {gid:<20} {archived}")
        
        print()
        print("=== USAGE ===")
        print("Copy the Project ID you want to use and add it to your .env file:")
        print("PROJECT_ID=your_project_id_here")
        
        return projects
        
    except ApiException as e:
        print(f"❌ Asana API Error: {e}")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    print("=== Asana Project ID Finder ===")
    print()
    
    projects = main()
    
    if projects is not None:
        print(f"\n🎉 Found {len(projects)} projects successfully!")
    else:
        print(f"\n💥 Failed to fetch projects. Please check your configuration.")