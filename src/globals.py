import ttkbootstrap as ttk
import tkinter as tk

# dummy data
rootFileNames = [
    {"name": "document.txt", "type": "File", "size": "12 KB"},
    {"name": "photo.jpg", "type": "File", "size": "284 KB"},
    {"name": "notes.pdf", "type": "File", "size": "96 KB"},
    {"name": "Documents", "type": "Directory", "size": ""},
    {"name": "Photos", "type": "Directory", "size": ""}
]  

documentsFileNames = [
    {"name": "document.txt", "type": "File", "size": "12 KB"},
    {"name": "photo.jpg", "type": "File", "size": "284 KB"}
]

photosFileNames = [
    {"name": "document.txt", "type": "File", "size": "12 KB"},
    {"name": "Projects", "type": "Directory", "size": ""}
]

projectsFileNames = [
    {"name": "document.txt", "type": "File", "size": "12 KB"},
    {"name": "photo.jpg", "type": "File", "size": "284 KB"},
    {"name": "notes.pdf", "type": "File", "size": "96 KB"}
]

fileNames = rootFileNames
folderFileNames = {
    "Documents": documentsFileNames,
    "Photos": photosFileNames,
    "Projects": projectsFileNames,
}

file_path = ""  # path of main.py
current_path = "root:"
selectedItem = ""  # focused item on Treeview
src = ""  # temp path for copying
theme = ""  # current theme
theme_mode = "" # light or dark
photo_ref = []  # keeps references of photos
font_size = "10"  # default is 10
items: ttk.Treeview  # holds treeview items
cwdLabel: ttk.Label

# upload operation
selected_upload_path = ""
selected_upload_name = ""

# file icons
folderIcon: list
fileIcon: list
backIcon: list
copyIcon: list
deleteIcon: list
fontIcon: list
appIcon: list
infoIcon: list
pasteIcon: list
reloadIcon: list
renameIcon: list
scaleIcon: list
themesIcon: list
exitIcon: list

# available themes
# Dark
solarD = "solar"
superheroD = "superhero"
Darkly = "darkly"
CyborgD = "cyborg"
VaporD = "vapor"
# Light
literaL = "litera"  # default theme
mintyL = "minty"
morphL = "morph"
yetiL = "yeti"
