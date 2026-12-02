import ttkbootstrap as ttk
import tkinter as tk
from tkinter import filedialog
import globals
import func

from functools import partial
from PIL import Image, ImageTk
from ttkbootstrap.dialogs import Messagebox
from ttkbootstrap.dialogs import Querybox
from ttkbootstrap import ToolTip


def create_window():
    # root = tk.Tk()
    root = ttk.Window(themename=globals.theme)
    root.title("RemoteStorage")
    root.geometry("1280x720")
    root.resizable(True, True)
    root.iconphoto(False, tk.PhotoImage(file=globals.file_path + "light/app.png"))
    return root


def refresh():
    # Refresh Header
    globals.cwdLabel.config(text=" " + globals.current_path, font=("TkDefaultFont", globals.font_size, "bold"))
    # --Refresh Header

    # Refresh Browse
    for i in globals.items.get_children():  # delete data from previous directory
        globals.items.delete(i)
    for i, entry in enumerate(globals.fileNames):
        try:
            name = entry["name"]
            item_type = entry["type"]
            size = entry.get("size", "")

            # insert
            if item_type == "Directory":
                globals.items.insert(
                    parent="",
                    index=i,
                    values=(name, item_type, ""),
                    image=globals.folderIcon[0],
                )
            else:
                globals.items.insert(
                    parent="",
                    index=i,
                    values=(
                        name,
                        item_type,
                        size,
                    ),
                    image=globals.fileIcon[0],
                )
        except Exception as e:
            print(e)
            pass
    # --Refresh Browse

    # Draw browse
    globals.items.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    # --Draw browse


def create_widgets(window):
    s = ttk.Style()

    # Color selection for theme
    if (globals.theme_mode == "dark"):
        bootstyle = "dark"
    else:
        bootstyle = "light"

    # Browse Frame
    browseFrame = ttk.Frame(window)
    scroll = ttk.Scrollbar(browseFrame, orient="vertical")
    globals.items = ttk.Treeview(
        browseFrame,
        columns=("Name", "Type", "Size"),
        yscrollcommand=scroll.set,
        height=15,
        style="Custom.Treeview",
    )
    scroll.config(command=globals.items.yview)  # scroll with mouse drag
    # --Browse Frame

    # Setup icons
    if (globals.theme_mode == "light"):
        globals.folderIcon = [tk.PhotoImage(file=globals.file_path + "light/Folder-icon.png"), "light/Folder-icon.png"]
        globals.fileIcon = [tk.PhotoImage(file=globals.file_path + "light/File-icon.png"), "light/File-icon.png"]
        globals.backIcon = [tk.PhotoImage(file=globals.file_path + "light/back.png"), "light/back.png"]
        globals.copyIcon = [tk.PhotoImage(file=globals.file_path + "light/copy.png"), "light/copy.png"]
        globals.deleteIcon = [tk.PhotoImage(file=globals.file_path + "light/delete.png"), "light/delete.png"]
        globals.fontIcon = [tk.PhotoImage(file=globals.file_path + "light/font.png"), "light/font.png"]
        globals.appIcon = [tk.PhotoImage(file=globals.file_path + "light/app.png"), "light/app.png"]
        globals.infoIcon = [tk.PhotoImage(file=globals.file_path + "light/info.png"), "light/info.png"]
        globals.pasteIcon = [tk.PhotoImage(file=globals.file_path + "light/paste.png"), "light/paste.png"]
        globals.reloadIcon = [tk.PhotoImage(file=globals.file_path + "light/reload.png"), "light/reload.png"]
        globals.renameIcon = [tk.PhotoImage(file=globals.file_path + "light/rename.png"), "light/rename.png"]
        globals.scaleIcon = [tk.PhotoImage(file=globals.file_path + "light/scale.png"), "light/scale.png"]
        globals.themesIcon = [tk.PhotoImage(file=globals.file_path + "light/themes.png"), "light/themes.png"]
        globals.exitIcon = [tk.PhotoImage(file=globals.file_path + "light/exit.png"), "light/exit.png"]
    else:
        globals.folderIcon = [tk.PhotoImage(file=globals.file_path + "dark/Folder-icon.png"), "dark/Folder-icon.png"]
        globals.fileIcon = [tk.PhotoImage(file=globals.file_path + "dark/File-icon.png"), "dark/File-icon.png"]
        globals.backIcon = [tk.PhotoImage(file=globals.file_path + "dark/back.png"), "dark/back.png"]
        globals.copyIcon = [tk.PhotoImage(file=globals.file_path + "dark/copy.png"), "dark/copy.png"]
        globals.deleteIcon = [tk.PhotoImage(file=globals.file_path + "dark/delete.png"), "dark/delete.png"]
        globals.fontIcon = [tk.PhotoImage(file=globals.file_path + "dark/font.png"), "dark/font.png"]
        globals.appIcon = [tk.PhotoImage(file=globals.file_path + "dark/app.png"), "dark/app.png"]
        globals.infoIcon = [tk.PhotoImage(file=globals.file_path + "dark/info.png"), "dark/info.png"]
        globals.pasteIcon = [tk.PhotoImage(file=globals.file_path + "dark/paste.png"), "dark/paste.png"]
        globals.reloadIcon = [tk.PhotoImage(file=globals.file_path + "dark/reload.png"), "dark/reload.png"]
        globals.renameIcon = [tk.PhotoImage(file=globals.file_path + "dark/rename.png"), "dark/rename.png"]
        globals.scaleIcon = [tk.PhotoImage(file=globals.file_path + "dark/scale.png"), "dark/scale.png"]
        globals.themesIcon = [tk.PhotoImage(file=globals.file_path + "dark/themes.png"), "dark/themes.png"]
        globals.exitIcon = [tk.PhotoImage(file=globals.file_path + "dark/exit.png"), "dark/exit.png"]

    # Header Frame
    refreshIcon = tk.PhotoImage(file=globals.file_path + globals.reloadIcon[1])
    backArrowIcon = tk.PhotoImage(file=globals.file_path + globals.backIcon[1])
    headerFrame = ttk.Frame()
    globals.cwdLabel = ttk.Label(
        headerFrame,
        text=" root:",
        relief="flat",
        # width=110,
    )
    backButton = ttk.Button(
        headerFrame,
        image=backArrowIcon,
        command=func.previous,
        bootstyle=bootstyle,
    )
    refreshButton = ttk.Button(
        headerFrame,
        command=refresh,
        image=refreshIcon,
        bootstyle=bootstyle,
    )

    # tooltips for buttons
    ToolTip(backButton, text="Back", bootstyle=("default", "inverse"))
    ToolTip(refreshButton, text="Refresh", bootstyle=("default", "inverse"))
    # --Header Frame

    # imgs
    open_img = Image.open(globals.file_path + globals.appIcon[1])
    open_photo = ImageTk.PhotoImage(open_img)

    refresh_img = Image.open(globals.file_path + globals.reloadIcon[1])
    refresh_photo = ImageTk.PhotoImage(refresh_img)

    rename_img = Image.open(globals.file_path + globals.renameIcon[1])
    rename_photo = ImageTk.PhotoImage(rename_img)

    info_img = Image.open(globals.file_path + globals.infoIcon[1])
    info_photo = ImageTk.PhotoImage(info_img)

    file_img = Image.open(globals.file_path + globals.fileIcon[1])
    file_photo = ImageTk.PhotoImage(file_img)

    dir_img = Image.open(globals.file_path + globals.folderIcon[1])
    dir_photo = ImageTk.PhotoImage(dir_img)

    themes_img = Image.open(globals.file_path + globals.themesIcon[1])
    themes_photo = ImageTk.PhotoImage(themes_img)

    scale_img = Image.open(globals.file_path + globals.scaleIcon[1])
    scale_photo = ImageTk.PhotoImage(scale_img)

    font_img = Image.open(globals.file_path + globals.fontIcon[1])
    font_photo = ImageTk.PhotoImage(font_img)

    copy_img = Image.open(globals.file_path + globals.copyIcon[1])
    copy_photo = ImageTk.PhotoImage(copy_img)

    paste_img = Image.open(globals.file_path + globals.pasteIcon[1])
    paste_photo = ImageTk.PhotoImage(paste_img)

    delete_img = Image.open(globals.file_path + globals.deleteIcon[1])
    delete_photo = ImageTk.PhotoImage(delete_img)

    # Right click menu
    m = ttk.Menu(window, tearoff=False, font=("TkDefaultFont", globals.font_size))
    m.add_command(
        label="Open",
        image=open_photo,
        compound="left",
        command=func.on_double_click,
    )
    m.add_separator()
    m.add_command(
        label="Upload File", image=file_photo, compound="left", command=upload_file_popup
    )
    m.add_command(
        label="New directory", image=dir_photo, compound="left", command=new_dir_popup
    )
    m.add_separator()
    m.add_command(
        label="Download",
        image=file_photo,
        compound="left",
        command=downloading_popup,
    )
    m.add_command(
        label="Copy",
        image=copy_photo,
        compound="left",
        command=func.copy,
    )
    m.add_command(
        label="Paste", image=paste_photo, compound="left", command=func.paste
    )
    m.add_command(
        label="Delete",
        image=delete_photo,
        compound="left",
        command=del_file_popup,
    )
    m.add_command(
        label="Rename",
        image=rename_photo,
        compound="left",
        command=rename_popup,
    )
    m.add_separator()
    m.add_command(
        label="Refresh",
        image=refresh_photo,
        compound="left",
        command=refresh,
    )
    # --Right click menu

    s.configure(".", font=("TkDefaultFont", globals.font_size))  # set font size
    s.configure("Treeview", rowheight=28)  # customize treeview
    s.configure(
        "Treeview.Heading", font=("TkDefaultFont", str(int(globals.font_size) + 1), "bold")
    )
    s.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])  # remove borders

    globals.items.column("#0", width=40, stretch=tk.NO)
    globals.items.column("Name", anchor=tk.W, width=150, minwidth=120)
    globals.items.column("Size", anchor=tk.CENTER, width=80, minwidth=60)
    globals.items.column("Type", anchor=tk.CENTER, width=120, minwidth=60)
    globals.items.heading(
        "Name",
        text="Name",
        anchor=tk.CENTER,
        command=partial(func.sort_col, "Name", False),
    )
    globals.items.heading(
        "Type",
        text="Type",
        anchor=tk.CENTER,
        command=partial(func.sort_col, "Type", False),
    )
    globals.items.heading(
        "Size",
        text="Size",
        anchor=tk.CENTER,
        command=partial(func.sort_col, "Size", False),
    )
    globals.items.bind(
        "<Double-1>",
        func.on_double_click,
    )  # command on double click
    globals.items.bind("<ButtonRelease-1>", func.select_item)
    globals.items.bind("<Button-3>", partial(func.on_right_click, m))  # command on right click
    globals.items.bind("<Up>", func.up_key)  # bind up arrow key
    globals.items.bind("<Down>", func.down_key)  # bind down arrow key
    # --Browse Frame

    # Menu bar
    bar = ttk.Menu(window, font=("TkDefaultFont", globals.font_size))
    window.config(menu=bar)

    file_menu = ttk.Menu(bar, tearoff=False, font=("TkDefaultFont", globals.font_size))
    file_menu.add_command(
        label="Open",
        image=open_photo,
        compound="left",
        command=func.on_double_click,
    )
    file_menu.add_command(
        label="Upload File",
        image=file_photo,
        compound="left",
        command=upload_file_popup,
    )
    file_menu.add_command(
        label="New directory", image=dir_photo, compound="left", command=new_dir_popup
    )
    file_menu.add_separator()
    file_menu.add_command(
        label="Download selected",
        image=file_photo,
        compound="left",
        command=downloading_popup,
    )
    file_menu.add_command(
        label="Copy selected",
        image=copy_photo,
        compound="left",
        command=func.copy,
    )
    file_menu.add_command(
        label="Paste selected", image=paste_photo, compound="left", command=func.paste
    )
    file_menu.add_command(
        label="Delete selected",
        image=delete_photo,
        compound="left",
        command=del_file_popup,
    )
    file_menu.add_command(
        label="Rename selected",
        image=rename_photo,
        compound="left",
        command=rename_popup,
    )
    file_menu.add_separator()
    file_menu.add_command(
        label="Exit", 
        image=globals.exitIcon[0],
        compound="left",
        command=window.destroy)

    sub_themes = ttk.Menu(bar, tearoff=False, font=("TkDefaultFont", globals.font_size))
    sub_themes.add_command(label="Darkly", command=partial(func.write_theme, globals.Darkly))
    sub_themes.add_command(label="Solar Dark", command=partial(func.write_theme, globals.solarD))
    sub_themes.add_command(
        label="Superhero Dark", command=partial(func.write_theme, globals.superheroD)
    )
    sub_themes.add_command(label="Cyborg Dark", command=partial(func.write_theme, globals.CyborgD))
    sub_themes.add_command(label="Vapor Dark", command=partial(func.write_theme, globals.VaporD))
    sub_themes.add_separator()
    sub_themes.add_command(label="Litera Light", command=partial(func.write_theme, globals.literaL))
    sub_themes.add_command(label="Minty Light", command=partial(func.write_theme, globals.mintyL))
    sub_themes.add_command(label="Morph Light", command=partial(func.write_theme, globals.morphL))
    sub_themes.add_command(label="Yeti Light", command=partial(func.write_theme, globals.yetiL))

    sub_font_size = ttk.Menu(bar, tearoff=False, font=("TkDefaultFont", globals.font_size))
    sub_font_size.add_command(label="14", command=partial(change_font_popup, 14))
    sub_font_size.add_command(label="12", command=partial(change_font_popup, 12))
    sub_font_size.add_command(label="11", command=partial(change_font_popup, 11))
    sub_font_size.add_command(
        label="10 - default", command=partial(change_font_popup, 10)
    )
    sub_font_size.add_command(label="9", command=partial(change_font_popup, 9))
    sub_font_size.add_command(label="8", command=partial(change_font_popup, 8))
    sub_font_size.add_command(label="7", command=partial(change_font_popup, 7))

    sub_scale = ttk.Menu(bar, tearoff=False, font=("TkDefaultFont", globals.font_size))
    sub_scale.add_command(label="150%", command=partial(func.change_scale, 1.5, s))
    sub_scale.add_command(label="125%", command=partial(func.change_scale, 1.25, s))
    sub_scale.add_command(label="100%", command=partial(func.change_scale, 1.0, s))
    sub_scale.add_command(label="75%", command=partial(func.change_scale, 0.75, s))
    sub_scale.add_command(label="50%", command=partial(func.change_scale, 0.5, s))

    preferences_menu = ttk.Menu(bar, tearoff=False, font=("TkDefaultFont", globals.font_size))
    preferences_menu.add_cascade(
        label="Themes", image=themes_photo, compound="left", menu=sub_themes
    )
    preferences_menu.add_cascade(
        label="Scale", image=scale_photo, compound="left", menu=sub_scale
    )
    preferences_menu.add_cascade(
        label="Font size", image=font_photo, compound="left", menu=sub_font_size
    )

    help_menu = ttk.Menu(bar, tearoff=False, font=("TkDefaultFont", globals.font_size))
    help_menu.add_command(
        label="Keybinds", image=info_photo, compound="left", command=keybinds
    )

    bar.add_cascade(label="File", menu=file_menu, underline=0)
    bar.add_cascade(label="Preferences", menu=preferences_menu, underline=0)
    bar.add_cascade(label="Help", menu=help_menu, underline=0)
    # --Menu bar

    # packs
    scroll.pack(side=tk.RIGHT, fill=tk.BOTH)
    backButton.pack(side=tk.LEFT, padx=5, pady=10, fill=tk.BOTH)
    globals.cwdLabel.pack(side=tk.LEFT, padx=5, pady=10, fill=tk.BOTH, expand=True)
    refreshButton.pack(side=tk.RIGHT, padx=5, pady=10, fill=tk.BOTH)

    headerFrame.pack(fill=tk.X)
    browseFrame.pack(fill=tk.BOTH, expand=True)

    # img references
    globals.photo_ref.append(backArrowIcon)
    globals.photo_ref.append(refreshIcon)
    globals.photo_ref.append(open_photo)
    globals.photo_ref.append(refresh_photo)
    globals.photo_ref.append(rename_photo)
    globals.photo_ref.append(info_photo)
    globals.photo_ref.append(file_photo)
    globals.photo_ref.append(dir_photo)
    globals.photo_ref.append(themes_photo)
    globals.photo_ref.append(scale_photo)
    globals.photo_ref.append(font_photo)
    globals.photo_ref.append(copy_photo)
    globals.photo_ref.append(paste_photo)
    globals.photo_ref.append(delete_photo)

    # wrappers for keybinds
    window.bind("<F5>", wrap_refresh)
    window.bind("<Delete>", wrap_del)
    window.bind("<Control-c>", wrap_copy)
    window.bind("<Control-v>", wrap_paste)
    window.bind("<Control-Shift-N>", wrap_new_dir)


# func wrappers
def wrap_refresh(event):  # wrapper for F5 bind
    refresh()


def wrap_new_dir(event):
    new_dir_popup()


def wrap_copy(event):  # wrapper for ctrl+c keybinds
    func.copy()


def wrap_paste(event):  # wrapper for ctrl+v keybinds
    func.paste()


def wrap_del(event):  # wrapper for delete keybind
    del_file_popup()


# popups
def warning_popup():
    Messagebox.show_info(
        message="Please restart the application to apply changes.", title="Info"
    )


def change_font_popup(size):
    warning_popup()
    func.change_font_size(size)


def keybinds():
    Messagebox.ok(
        message="Copy - <Control + C>\nPaste - <Control + V>\nDelete - <Del>\n"
        + "New Directory - <Control + Shift + N>\nRefresh - <F5>\n"
        + "Select up - <Arrow key up>\nSelect down - <Arrow key down>",
        title="Info",
    )


def not_implemented_yet():
    Messagebox.show_info(
        message="This operation has not been implemented yet.",
        title="Not implemented yet",
    )


def downloading_popup():
    if globals.items.focus() != "":
        not_implemented_yet()

    else:
        Messagebox.show_info(
            message="There is no selected file to download.", title="Info"
        )


def same_path():
    Messagebox.show_info(
        message="The file cannot be copied into the same folder.",
        title="Same path",
    )


def upload_file_popup():
    selected_path = filedialog.askopenfilename(title="Select a file to upload")
    if not selected_path:
        return

    default_name = selected_path.replace("\\", "/").rsplit("/", 1)[-1]
    remote_name = Querybox.get_string(
        prompt="File name:",
        title="Upload file",
        initialvalue=default_name,
    )
    if remote_name is None:
        return

    globals.selected_upload_path = selected_path
    globals.selected_upload_name = remote_name


def new_dir_popup():
    name = Querybox.get_string(prompt="Name: ", title="New directory")
    if name is None:
        name = ""
    if name != "":
        refresh()


def rename_popup():
    if globals.items.focus() != "":
        name = Querybox.get_string(prompt="Name: ", title="Rename")
        if name is None:
            name = ""
        refresh()
    else:
        Messagebox.show_info(
            message="There is no selected file or directory.", title="Info"
        )


def del_file_popup():
    if globals.items.focus() != "":  # if there is a focused item
        selected_values = globals.items.item(globals.items.focus())["values"]
        if selected_values[1] == "Directory":
            not_implemented_yet()
            return

        answer = Messagebox.yesno(
            message="Are you sure?\nThis file will be deleted permanently.",
            alert=True,
        )
        if answer == "Yes":
            func.del_file()
            refresh()
        else:
            return
    else:
        Messagebox.show_info(
            message="There is no selected file or directory.", title="Info"
        )


