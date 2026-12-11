
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from PIL import Image, ImageOps
import threading
import vtracer

files = []

def add_images():
    selected = filedialog.askopenfilenames(
        filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.webp *.tif")]
    )
    for item in selected:
        if item not in files:
            files.append(item)
            image_list.insert("end", item)

def add_folder():
    folder = filedialog.askdirectory()
    if folder:
        for p in Path(folder).iterdir():
            if p.suffix.lower() in {
                ".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif"
            } and str(p) not in files:
                files.append(str(p))
                image_list.insert("end", str(p))

def convert():
    if not files:
        messagebox.showwarning("Notice", "Select images first")
        return

    output = filedialog.askdirectory(title="Choose output folder")
    if not output:
        return

    button.config(state="disabled")
    status.set("Converting images...")

    def work():
        success = 0
        errors = []

        for filename in files:
            try:
                source = Path(filename)
                destination = Path(output) / (source.stem + ".svg")
                count = 2

                while destination.exists():
                    destination = Path(output) / (
                        source.stem + f"_{count}.svg"
                    )
                    count += 1

                temp = Path(output) / (source.stem + "_temp.png")

                with Image.open(source) as img:
                    img = ImageOps.exif_transpose(img).convert("L")
                    img = ImageOps.autocontrast(img, cutoff=1)
                    img = img.point(
                        lambda x: 255 if x >= 175 else 0
                    )
                    img.save(temp)

                vtracer.convert_image_to_svg_py(
                    str(temp),
                    str(destination),
                    colormode="binary",
                    hierarchical="stacked",
                    mode="spline",
                    filter_speckle=1,
                    color_precision=6,
                    layer_difference=16,
                    corner_threshold=60,
                    length_threshold=1.0,
                    max_iterations=15,
                    splice_threshold=45
                )

                temp.unlink(missing_ok=True)
                success += 1

            except Exception as error:
                errors.append(Path(filename).name + ": " + str(error))

        root.after(0, finish, success, errors, output)

    threading.Thread(target=work, daemon=True).start()

def finish(success, errors, output):
    button.config(state="normal")
    status.set(f"Completed: {success} images")
    message = f"Converted: {success}\nOutput: {output}"
    if errors:
        message += "\n\nErrors:\n" + "\n".join(errors[:5])
    messagebox.showinfo("Finished", message)

root = tk.Tk()
root.title("Textbook True Vector SVG Converter")
root.geometry("650x500")

tk.Label(
    root,
    text="TRUE VECTOR SVG CONVERTER",
    font=("Arial", 17, "bold")
).pack(pady=15)

tk.Button(root, text="Add Images", command=add_images).pack(pady=5)
tk.Button(root, text="Add Folder", command=add_folder).pack(pady=5)

image_list = tk.Listbox(root, width=85, height=12)
image_list.pack(padx=15, pady=10, fill="both", expand=True)

button = tk.Button(
    root,
    text="CONVERT TO TRUE VECTOR SVG",
    command=convert,
    bg="green",
    fg="white",
    font=("Arial", 11, "bold")
)
button.pack(pady=10)

status = tk.StringVar(value="Ready")
tk.Label(root, textvariable=status).pack(pady=5)

root.mainloop()
