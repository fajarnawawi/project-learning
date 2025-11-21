#!/usr/bin/env python3
"""
Notes App - Desktop GUI with cloud storage (DynamoDB)
Demonstrates: Tkinter GUI, AWS SDK (boto3), cloud data persistence
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError, NoCredentialsError
import uuid
from datetime import datetime

# AWS Configuration
TABLE_NAME = "Notes"
AWS_REGION = "us-east-1"  # Change to your region


class NotesApp:
    """Main application class."""

    def __init__(self, root):
        self.root = root
        self.root.title("Notes App - Cloud Storage")
        self.root.geometry("800x600")

        # Initialize AWS DynamoDB
        try:
            self.dynamodb = boto3.resource('dynamodb', region_name=AWS_REGION)
            self.table = self.dynamodb.Table(TABLE_NAME)
            self.check_table_exists()
        except NoCredentialsError:
            messagebox.showerror(
                "AWS Credentials Error",
                "AWS credentials not found.\n\n"
                "Please run: aws configure\n"
                "Or set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables."
            )
            root.destroy()
            return
        except Exception as e:
            messagebox.showerror("AWS Error", f"Failed to connect to DynamoDB:\n{e}")
            root.destroy()
            return

        self.setup_ui()
        self.load_notes()

    def check_table_exists(self):
        """Check if DynamoDB table exists."""
        try:
            self.table.load()
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                messagebox.showerror(
                    "Table Not Found",
                    f"DynamoDB table '{TABLE_NAME}' does not exist.\n\n"
                    "Please create it in AWS Console:\n"
                    "1. Go to DynamoDB service\n"
                    "2. Create table with name: Notes\n"
                    "3. Partition key: NoteID (String)"
                )
                raise

    def setup_ui(self):
        """Setup the user interface."""
        # Top frame for buttons
        button_frame = ttk.Frame(self.root, padding="10")
        button_frame.pack(fill=tk.X)

        ttk.Button(button_frame, text="New Note", command=self.new_note).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Save", command=self.save_note).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete", command=self.delete_note).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.load_notes).pack(side=tk.LEFT, padx=5)

        # Main content area
        content_frame = ttk.Frame(self.root, padding="10")
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Left panel - Notes list
        list_frame = ttk.Frame(content_frame, width=250)
        list_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))

        ttk.Label(list_frame, text="Your Notes", font=('Arial', 12, 'bold')).pack()

        # Listbox with scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.notes_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set)
        self.notes_listbox.pack(fill=tk.BOTH, expand=True)
        self.notes_listbox.bind('<<ListboxSelect>>', self.on_note_select)

        scrollbar.config(command=self.notes_listbox.yview)

        # Right panel - Note editor
        editor_frame = ttk.Frame(content_frame)
        editor_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Title entry
        ttk.Label(editor_frame, text="Title:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        self.title_entry = ttk.Entry(editor_frame, font=('Arial', 12))
        self.title_entry.pack(fill=tk.X, pady=(0, 10))

        # Content text area
        ttk.Label(editor_frame, text="Content:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        self.content_text = scrolledtext.ScrolledText(
            editor_frame,
            wrap=tk.WORD,
            font=('Arial', 11),
            height=20
        )
        self.content_text.pack(fill=tk.BOTH, expand=True)

        # Status bar
        self.status_label = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)

        # Store current note ID
        self.current_note_id = None
        self.notes_data = []

    def new_note(self):
        """Create a new note."""
        self.current_note_id = None
        self.title_entry.delete(0, tk.END)
        self.content_text.delete(1.0, tk.END)
        self.title_entry.focus()
        self.update_status("New note created")

    def save_note(self):
        """Save note to DynamoDB."""
        title = self.title_entry.get().strip()
        content = self.content_text.get(1.0, tk.END).strip()

        if not title:
            messagebox.showwarning("Missing Title", "Please enter a title for the note.")
            return

        if not content:
            messagebox.showwarning("Missing Content", "Please enter some content for the note.")
            return

        try:
            # Generate new ID if creating new note
            if not self.current_note_id:
                self.current_note_id = str(uuid.uuid4())

            # Save to DynamoDB
            self.table.put_item(
                Item={
                    'NoteID': self.current_note_id,
                    'Title': title,
                    'Content': content,
                    'LastModified': datetime.now().isoformat()
                }
            )

            self.update_status(f"Note '{title}' saved successfully")
            self.load_notes()

        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save note:\n{e}")

    def load_notes(self):
        """Load all notes from DynamoDB."""
        try:
            response = self.table.scan()
            self.notes_data = response.get('Items', [])

            # Sort by last modified
            self.notes_data.sort(key=lambda x: x.get('LastModified', ''), reverse=True)

            # Update listbox
            self.notes_listbox.delete(0, tk.END)
            for note in self.notes_data:
                display_text = note.get('Title', 'Untitled')
                self.notes_listbox.insert(tk.END, display_text)

            self.update_status(f"Loaded {len(self.notes_data)} notes")

        except Exception as e:
            messagebox.showerror("Load Error", f"Failed to load notes:\n{e}")

    def on_note_select(self, event):
        """Handle note selection from listbox."""
        selection = self.notes_listbox.curselection()
        if not selection:
            return

        index = selection[0]
        note = self.notes_data[index]

        self.current_note_id = note['NoteID']
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, note.get('Title', ''))

        self.content_text.delete(1.0, tk.END)
        self.content_text.insert(1.0, note.get('Content', ''))

        last_modified = note.get('LastModified', '')
        if last_modified:
            try:
                dt = datetime.fromisoformat(last_modified)
                formatted = dt.strftime('%Y-%m-%d %H:%M')
                self.update_status(f"Last modified: {formatted}")
            except:
                self.update_status("Note loaded")
        else:
            self.update_status("Note loaded")

    def delete_note(self):
        """Delete current note from DynamoDB."""
        if not self.current_note_id:
            messagebox.showwarning("No Note Selected", "Please select a note to delete.")
            return

        title = self.title_entry.get()
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{title}'?"
        )

        if not confirm:
            return

        try:
            self.table.delete_item(Key={'NoteID': self.current_note_id})
            self.update_status(f"Note '{title}' deleted")
            self.new_note()
            self.load_notes()

        except Exception as e:
            messagebox.showerror("Delete Error", f"Failed to delete note:\n{e}")

    def update_status(self, message):
        """Update status bar."""
        self.status_label.config(text=message)


def main():
    """Main entry point."""
    root = tk.Tk()
    app = NotesApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
