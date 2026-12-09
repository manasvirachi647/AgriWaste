import shutil, os

src = 'docs/index.html'
for dest in ['capacitor_app/dist/index.html', 'capacitor_app/android/app/src/main/assets/public/index.html']:
    if os.path.exists(dest):
        shutil.copyfile(src, dest)
        print("Copied to", dest)
