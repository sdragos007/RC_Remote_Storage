import os
import shutil
import globals
import threading
import subprocess

from functools import partial
from sys import platform
import ui


def read_theme():
    with open(globals.file_path + "../res/theme.txt") as f:  # closes file automatically
        globals.theme = f.readline()
        if (globals.theme == globals.literaL or globals.theme == globals.mintyL 
            or globals.theme == globals.morphL or globals.theme == globals.yetiL):
            globals.theme_mode = "light"
        else:
            globals.theme_mode = "dark"
    if globals.theme == "":  # if theme.txt is empty, set default theme
        globals.theme = globals.literaL
        globals.theme_mode = "light"


def read_font():
    with open(globals.file_path + "../res/font.txt") as f:  # closes file automatically
        globals.font_size = f.readline()
    if globals.font_size == "":  # if font.txt is empty, set default font
        globals.font_size = 10


def previous():
    globals.fileNames = globals.rootFileNames
    globals.current_path = "root:"
    ui.refresh()


def on_double_click(event=None):
    iid = globals.items.focus()
    if not iid:
        return

    previous_files = globals.fileNames
    previous_path = globals.current_path
    try:
        values = globals.items.item(iid)["values"]
        name, item_type = values[0], values[1]
        if item_type == "Directory":
            globals.fileNames = globals.folderFileNames[name]
            globals.current_path = ("root:" + name if previous_path == "root:" else previous_path + "/" + name)
        else:
            ui.not_implemented_yet()
        ui.refresh()
    except Exception as e:
        print(e)
        globals.fileNames = previous_files
        globals.current_path = previous_path
        ui.refresh()


def on_right_click(m, event):
    select_item(event)
    try:
        m.tk_popup(event.x_root + 1, event.y_root + 1)
    finally:
        m.grab_release()


def del_file():
    return


def copy():
    iid = globals.items.focus()
    if not iid:
        return

    values = globals.items.item(iid)["values"]
    item_name, item_type = values[0], values[1]
    if item_type == "Directory":
        globals.src = ""
        ui.not_implemented_yet()
        return

    separator = "" if globals.current_path.endswith(":") else "/"
    globals.src = globals.current_path + separator + item_name


def paste():
    source = globals.src
    if not source.startswith("root:"):
        return

    source_relative_path = source[len("root:"):]
    if not source_relative_path or source_relative_path.endswith("/"):
        return

    source_parent_relative, _, source_name = source_relative_path.rpartition("/")
    source_parent = "root:" + source_parent_relative
    destination = globals.current_path.rstrip("/")

    if not source_name or source_parent == destination:
        if source_name and source_parent == destination:
            ui.same_path()
        return

    ui.refresh()


def up_key(event):
    iid = globals.items.focus()
    iid = globals.items.prev(iid)
    if iid:
        globals.items.selection_set(iid)
        globals.selectedItem = globals.items.item(iid)["values"][0]
        print(globals.selectedItem)
    else:
        pass


def down_key(event):
    iid = globals.items.focus()
    iid = globals.items.next(iid)
    if iid:
        globals.items.selection_set(iid)
        globals.selectedItem = globals.items.item(iid)["values"][0]
        print(globals.selectedItem)
    else:
        pass


def sort_col(col, reverse):
    l = [(globals.items.set(k, col), k) for k in globals.items.get_children("")]
    if col == "Name" or col == "Type":
        l.sort(reverse=reverse)
    elif col == "Size":
        l = sorted(l, key=sort_key_size, reverse=reverse)

    # rearrange items in sorted positions
    for index, (val, k) in enumerate(l):
        globals.items.move(k, "", index)

    # reverse sort next time
    globals.items.heading(col, command=partial(sort_col, col, not reverse))


def sort_key_size(item):
    num_size = item[0].split(" ")[0]
    if num_size != "":
        return int(num_size)
    else:
        return -1  # if it's a directory, give it negative size value, for sorting


def select_item(event):
    # selectedItemID = items.focus()
    iid = globals.items.identify_row(event.y)
    if iid:
        globals.items.selection_set(iid)
        globals.selectedItem = globals.items.item(iid)["values"][0]
        print(globals.selectedItem)
        globals.items.focus(iid)  # Give focus to iid
    else:
        pass


def write_theme(theme):
    with open(
        globals.file_path + "../res/theme.txt", "w"
    ) as f:  # closes file automatically
        f.write(theme)
    ui.warning_popup()


def change_scale(multiplier, s):
    scale = round(multiplier * 28)  # 28 is default
    s.configure("Treeview", rowheight=scale)


def change_font_popup(size):
    ui.warning_popup()
    change_font_size(size)


def change_font_size(size):
    with open(
        globals.file_path + "../res/font.txt", "w"
    ) as f:  # closes file automatically
        f.write(str(size))
