#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Simplified User Interface Module
------------------------------
Provides a streamlined GUI for the AdsPower script generator.
"""

import os
import sys
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading

class AdsPowerScriptGeneratorUI:
    """Simplified UI for AdsPower script generation."""
    
    def __init__(self, root, script_generator=None, proxy_manager=None):
        """Initialize the UI."""
        self.root = root
        self.root.title("AdsPower Script Generator")
        self.root.geometry("800x600")
        
        # Initialize components
        self.script_generator = script_generator
        self.proxy_manager = proxy_manager
        
        # Initialize variables
        self.urls = []
        self.output_file = tk.StringVar(value="ads_script.json")
        self.page_count = tk.IntVar(value=5)
        self.use_proxies = tk.BooleanVar(value=False)
        
        # Create UI
        self._create_main_frame()
        self._create_status_bar()
        
    def _create_main_frame(self):
        """Create the main frame with tabs."""
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create tabs
        config_tab = ttk.Frame(notebook)
        proxy_tab = ttk.Frame(notebook)
        preview_tab = ttk.Frame(notebook)
        
        notebook.add(config_tab, text="Script Configuration")
        notebook.add(proxy_tab, text="Proxy Management")
        notebook.add(preview_tab, text="Script Preview")
        
        # Configure tabs
        self._setup_config_tab(config_tab)
        self._setup_proxy_tab(proxy_tab)
        self._setup_preview_tab(preview_tab)
        
        # Store reference to notebook and tabs
        self.notebook = notebook
        self.preview_tab = preview_tab
        
    def _setup_config_tab(self, parent):
        """Set up the script configuration tab."""
        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Output file
        file_frame = ttk.Frame(frame)
        file_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(file_frame, text="Output File:").pack(side=tk.LEFT, padx=5)
        ttk.Entry(file_frame, textvariable=self.output_file, width=40).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(file_frame, text="Browse", command=self._browse_output).pack(side=tk.LEFT, padx=5)
        
        # Page count
        page_frame = ttk.Frame(frame)
        page_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(page_frame, text="Number of Pages:").pack(side=tk.LEFT, padx=5)
        ttk.Spinbox(page_frame, from_=1, to=20, textvariable=self.page_count, width=5).pack(side=tk.LEFT, padx=5)
        
        # URLs
        url_frame = ttk.LabelFrame(frame, text="Target URLs")
        url_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # URL listbox with scrollbar
        url_list_frame = ttk.Frame(url_frame)
        url_list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.url_listbox = tk.Listbox(url_list_frame, height=6)
        self.url_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        url_scrollbar = ttk.Scrollbar(url_list_frame, orient=tk.VERTICAL, command=self.url_listbox.yview)
        url_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.url_listbox.config(yscrollcommand=url_scrollbar.set)
        
        # URL buttons
        url_button_frame = ttk.Frame(url_frame)
        url_button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(url_button_frame, text="Add URL", command=self._add_url).pack(side=tk.LEFT, padx=2)
        ttk.Button(url_button_frame, text="Remove URL", command=self._remove_url).pack(side=tk.LEFT, padx=2)
        
        # Proxy option
        proxy_frame = ttk.Frame(frame)
        proxy_frame.pack(fill=tk.X, pady=5)
        
        ttk.Checkbutton(proxy_frame, text="Use Proxies", variable=self.use_proxies).pack(side=tk.LEFT, padx=5)
        
        # Generate button
        ttk.Button(frame, text="Generate Script", command=self._generate_script).pack(pady=10)
        
    def _setup_proxy_tab(self, parent):
        """Set up the proxy management tab."""
        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Proxy actions
        action_frame = ttk.Frame(frame)
        action_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(action_frame, text="Scrape Proxies", command=self._scrape_proxies).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Validate Proxies", command=self._validate_proxies).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Save Proxies", command=self._save_proxies).pack(side=tk.LEFT, padx=5)
        
        # Proxy list
        list_frame = ttk.LabelFrame(frame, text="Available Proxies")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Create treeview for proxies
        columns = ("host", "port", "type", "status")
        self.proxy_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        # Define headings
        self.proxy_tree.heading("host", text="Host")
        self.proxy_tree.heading("port", text="Port")
        self.proxy_tree.heading("type", text="Type")
        self.proxy_tree.heading("status", text="Status")
        
        # Column widths
        self.proxy_tree.column("host", width=150)
        self.proxy_tree.column("port", width=50)
        self.proxy_tree.column("type", width=80)
        self.proxy_tree.column("status", width=80)
        
        # Add scrollbar
        proxy_scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.proxy_tree.yview)
        self.proxy_tree.configure(yscrollcommand=proxy_scroll.set)
        
        # Place the treeview and scrollbar
        self.proxy_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        proxy_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
        
    def _setup_preview_tab(self, parent):
        """Set up the script preview tab."""
        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Preview text area
        self.preview_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        self.preview_text.pack(fill=tk.BOTH, expand=True, pady=5)
        self.preview_text.config(font=("Consolas", 10))
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(button_frame, text="Copy to Clipboard", command=self._copy_to_clipboard).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Save As...", command=self._save_as).pack(side=tk.LEFT, padx=5)
        
    def _create_status_bar(self):
        """Create the status bar."""
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def _set_status(self, message):
        """Set the status bar message."""
        self.status_var.set(message)
        self.root.update_idletasks()
        
    def _browse_output(self):
        """Browse for output file."""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=self.output_file.get()
        )
        if filename:
            self.output_file.set(filename)
            
    def _add_url(self):
        """Add a URL to the list."""
        url = tk.simpledialog.askstring("Add URL", "Enter URL (include http:// or https://)")
        if url:
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            self.urls.append(url)
            self.url_listbox.insert(tk.END, url)
            
    def _remove_url(self):
        """Remove selected URL from the list."""
        selection = self.url_listbox.curselection()
        if selection:
            index = selection[0]
            self.url_listbox.delete(index)
            self.urls.pop(index)
            
    def _generate_script(self):
        """Generate the script based on current settings."""
        if not self.urls:
            messagebox.showwarning("No URLs", "Please add at least one URL.")
            return
            
        self.root.config(cursor="wait")
        self._set_status("Generating script...")
        
        # Run in a separate thread
        threading.Thread(target=self._generate_script_thread).start()
        
    def _generate_script_thread(self):
        """Generate script in a separate thread."""
        try:
            # Get selected proxies if enabled
            selected_proxies = []
            if self.use_proxies.get() and self.proxy_manager:
                selected_proxies = self.proxy_manager.get_valid_proxies()
                
            # Update script generator with current settings
            self.script_generator.page_count = self.page_count.get()
            self.script_generator.urls = self.urls
            self.script_generator.proxies = selected_proxies
            
            # Generate script
            script = self.script_generator.generate()
            
            # Update UI in the main thread
            self.root.after(0, lambda: self._update_preview(script))
            self.root.after(0, lambda: self._set_status("Script generated successfully"))
            self.root.after(0, lambda: self.notebook.select(self.preview_tab))
            self.root.after(0, lambda: self.root.config(cursor=""))
            
            # Save script if output file is specified
            if self.output_file.get():
                with open(self.output_file.get(), 'w') as f:
                    json.dump(script, f, indent=2)
                self.root.after(0, lambda: self._set_status(f"Script saved to {self.output_file.get()}"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Generation Error", f"Error generating script: {str(e)}"))
            self.root.after(0, lambda: self._set_status("Error generating script"))
            self.root.after(0, lambda: self.root.config(cursor=""))
            
    def _update_proxy_list(self):
        """Update the proxy list in the UI."""
        # Clear existing items
        for item in self.proxy_tree.get_children():
            self.proxy_tree.delete(item)
            
        # Add proxies to the treeview
        if self.proxy_manager and self.proxy_manager.proxies:
            for proxy in self.proxy_manager.proxies:
                status = "Valid" if proxy.is_valid else "Invalid"
                
                self.proxy_tree.insert("", tk.END, values=(
                    proxy.host,
                    proxy.port,
                    proxy.type,
                    status
                ))
                
    def _scrape_proxies(self):
        """Scrape proxies from public sources."""
        if not self.proxy_manager:
            messagebox.showwarning("No Proxy Manager", "Proxy manager not initialized.")
            return
            
        self.root.config(cursor="wait")
        self._set_status("Scraping proxies...")
        
        # Run in a separate thread
        threading.Thread(target=self._scrape_proxies_thread).start()
        
    def _scrape_proxies_thread(self):
        """Scrape proxies in a separate thread."""
        try:
            count = self.proxy_manager.scrape_proxies()
            self.root.after(0, lambda: self._update_proxy_list())
            self.root.after(0, lambda: self._set_status(f"Scraped {count} proxies"))
            self.root.after(0, lambda: self.root.config(cursor=""))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Scraping Error", f"Error scraping proxies: {str(e)}"))
            self.root.after(0, lambda: self._set_status("Error scraping proxies"))
            self.root.after(0, lambda: self.root.config(cursor=""))
            
    def _validate_proxies(self):
        """Validate the scraped proxies."""
        if not self.proxy_manager or not self.proxy_manager.proxies:
            messagebox.showwarning("No Proxies", "No proxies to validate. Please scrape proxies first.")
            return
            
        self.root.config(cursor="wait")
        self._set_status("Validating proxies...")
        
        # Run in a separate thread
        threading.Thread(target=self._validate_proxies_thread).start()
        
    def _validate_proxies_thread(self):
        """Validate proxies in a separate thread."""
        try:
            valid_count = self.proxy_manager.validate_proxies()
            self.root.after(0, lambda: self._update_proxy_list())
            self.root.after(0, lambda: self._set_status(f"Found {valid_count} valid proxies"))
            self.root.after(0, lambda: self.root.config(cursor=""))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Validation Error", f"Error validating proxies: {str(e)}"))
            self.root.after(0, lambda: self._set_status("Error validating proxies"))
            self.root.after(0, lambda: self.root.config(cursor=""))
            
    def _save_proxies(self):
        """Save proxies to a file."""
        if not self.proxy_manager or not self.proxy_manager.proxies:
            messagebox.showwarning("No Proxies", "No proxies to save.")
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="proxies.txt"
        )
        
        if filename:
            try:
                count = self.proxy_manager.save_to_file(filename, valid_only=True)
                self._set_status(f"Saved {count} proxies to {filename}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Error saving proxies: {str(e)}")
                
    def _update_preview(self, script):
        """Update the preview with the generated script."""
        self.preview_text.delete(1.0, tk.END)
        formatted_json = json.dumps(script, indent=2)
        self.preview_text.insert(tk.END, formatted_json)
        
    def _copy_to_clipboard(self):
        """Copy the script to clipboard."""
        self.root.clipboard_clear()
        self.root.clipboard_append(self.preview_text.get(1.0, tk.END))
        self._set_status("Script copied to clipboard")
        
    def _save_as(self):
        """Save the script with a new filename."""
        if not self.preview_text.get(1.0, tk.END).strip():
            messagebox.showwarning("No Script", "No script has been generated yet.")
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=self.output_file.get()
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write(self.preview_text.get(1.0, tk.END))
                self._set_status(f"Script saved to {filename}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Error saving script: {str(e)}")


def run_ui(script_generator=None, proxy_manager=None):
    """Run the UI application."""
    root = tk.Tk()
    app = AdsPowerScriptGeneratorUI(root, script_generator, proxy_manager)
    root.mainloop()
    return app