import asana
import pandas as pd
import os
from asana.rest import ApiException
from dotenv import load_dotenv
import json
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

# 🔹 Use your Asana Personal Access Token
ASANA_PAT = os.getenv("ASANA_PAT")
PROJECT_ID = os.getenv("PROJECT_ID", "1206601659692567")

# Configure the Asana client
configuration = asana.Configuration()
configuration.access_token = ASANA_PAT
api_client = asana.ApiClient(configuration)

def extract_story_data(stories_api, gid):
    """Extract all story data for a specific task GID"""
    try:
        print(f"  Extracting stories for GID: {gid}")
        
        # Get all stories for this task
        stories_generator = stories_api.get_stories_for_task(gid, {
            'opt_fields': [
                'gid', 'type', 'text', 'created_at', 'created_by', 
                'resource_subtype', 'target', 'source'
            ]
        })
        
        stories = list(stories_generator)
        print(f"  Found {len(stories)} stories")
        
        story_data = []
        for story in stories:
            story_info = {
                'task_gid': gid,
                'story_gid': story.get('gid', ''),
                'type': story.get('type', ''),
                'subtype': story.get('resource_subtype', ''),
                'text': story.get('text', ''),
                'created_at': story.get('created_at', ''),
                'created_by': story.get('created_by', {}).get('name', 'Unknown') if story.get('created_by') else 'Unknown',
                'target': story.get('target', {}).get('name', '') if story.get('target') else '',
                'source': story.get('source', '')
            }
            story_data.append(story_info)
        
        return story_data
        
    except Exception as e:
        print(f"  ❌ Error extracting stories for {gid}: {e}")
        return []

def extract_task_basic_info(tasks_api, gid):
    """Extract basic task information that we can access"""
    try:
        task = tasks_api.get_task(gid, {'opt_fields': ['gid', 'name', 'completed', 'created_at', 'modified_at']})
        
        return {
            'gid': gid,
            'name': task.get('name', 'Unknown'),
            'completed': task.get('completed', False),
            'created_at': task.get('created_at', ''),
            'modified_at': task.get('modified_at', '')
        }
    except Exception as e:
        print(f"  ❌ Error getting basic info for {gid}: {e}")
        return {
            'gid': gid,
            'name': 'Unknown',
            'completed': False,
            'created_at': '',
            'modified_at': ''
        }

def main():
    """Main function to extract all available story data"""
    print("=== Asana Story Data Extractor ===")
    print(f"Project ID: {PROJECT_ID}")
    print()
    
    try:
        # Create API instances
        tasks_api = asana.TasksApi(api_client)
        stories_api = asana.StoriesApi(api_client)
        
        # Read GIDs from our previous export
        try:
            gid_df = pd.read_csv("data/task_gids.csv")
            gids = gid_df['gid'].tolist()
            print(f"Found {len(gids)} GIDs to process")
        except FileNotFoundError:
            print("❌ task_gids.csv not found. Please run asana_export.py first.")
            return
        
        # Process each GID
        all_stories = []
        task_info = []
        
        for i, gid in enumerate(gids, 1):
            print(f"\n--- Processing {i}/{len(gids)} ---")
            
            # Get basic task info
            basic_info = extract_task_basic_info(tasks_api, gid)
            task_info.append(basic_info)
            
            # Extract story data
            stories = extract_story_data(stories_api, gid)
            all_stories.extend(stories)
            
            # Show progress
            if i % 100 == 0:
                print(f"  Progress: {i}/{len(gids)} tasks processed, {len(all_stories)} total stories")
        
        # Save story data
        if all_stories:
            stories_df = pd.DataFrame(all_stories)
            stories_output = "data/all_stories.csv"
            stories_df.to_csv(stories_output, index=False)
            
            print(f"\n✅ Successfully extracted {len(all_stories)} stories")
            print(f"✅ Stories saved to: {stories_output}")
            print(f"✅ Stories DataFrame shape: {stories_df.shape}")
            
            # Show story type breakdown
            story_types = stories_df['type'].value_counts()
            print(f"\n=== STORY TYPES BREAKDOWN ===")
            for story_type, count in story_types.items():
                print(f"  {story_type}: {count}")
            
            # Show sample stories
            print(f"\n=== SAMPLE STORIES ===")
            for i, story in enumerate(all_stories[:5], 1):
                print(f"Story {i}:")
                print(f"  Task GID: {story['task_gid']}")
                print(f"  Type: {story['type']} ({story['subtype']})")
                print(f"  Text: {story['text'][:100]}..." if len(story['text']) > 100 else f"  Text: {story['text']}")
                print(f"  Created by: {story['created_by']}")
                print(f"  Created at: {story['created_at']}")
                print()
        else:
            print("❌ No stories found")
        
        # Save task info
        if task_info:
            tasks_df = pd.DataFrame(task_info)
            tasks_output = "data/task_basic_info.csv"
            tasks_df.to_csv(tasks_output, index=False)
            
            print(f"✅ Task info saved to: {tasks_output}")
            print(f"✅ Tasks DataFrame shape: {tasks_df.shape}")
        
        # Create summary
        summary = {
            'extraction_date': datetime.now().isoformat(),
            'total_tasks': len(gids),
            'total_stories': len(all_stories),
            'stories_per_task': len(all_stories) / len(gids) if gids else 0,
            'story_types': dict(stories_df['type'].value_counts()) if all_stories else {}
        }
        
        with open("data/extraction_summary.json", "w") as f:
            json.dump(summary, f, indent=2)
        
        print(f"\n✅ Summary saved to: data/extraction_summary.json")
        print(f"\n🎉 Extraction completed successfully!")
        print(f"📊 Total: {len(gids)} tasks, {len(all_stories)} stories")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
