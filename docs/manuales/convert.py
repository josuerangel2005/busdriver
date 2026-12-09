"""Open a DOCX in headless LibreOffice, refresh its table of contents, save it and export a PDF."""
import subprocess, sys, time, os, uno
from com.sun.star.beans import PropertyValue

def prop(name, value):
    p = PropertyValue(); p.Name = name; p.Value = value; return p

def main(paths):
    port = 2083
    proc = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore",
                             f"--accept=socket,host=127.0.0.1,port={port};urp;"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ctx = uno.getComponentContext()
        resolver = ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", ctx)
        for _ in range(60):
            try:
                remote = resolver.resolve(f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext"); break
            except Exception:
                time.sleep(0.5)
        desktop = None
        desktop = remote.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", remote)
        for path in paths:
            url = uno.systemPathToFileUrl(os.path.abspath(path))
            doc = desktop.loadComponentFromURL(url, "_blank", 0, (prop("Hidden", True),))
            idx = doc.getDocumentIndexes()
            for i in range(idx.getCount()):
                idx.getByIndex(i).update()
            doc.refresh()
            for i in range(idx.getCount()):
                idx.getByIndex(i).update()
            doc.storeToURL(url, (prop("FilterName", "MS Word 2007 XML"),))
            doc.storeToURL(url[:-5] + ".pdf", (prop("FilterName", "writer_pdf_Export"),))
            doc.close(True)
            print("converted", path)
    finally:
        try:
            desktop.terminate()
        except Exception:
            pass
        proc.terminate()
        proc.wait(timeout=30)

if __name__ == "__main__":
    main(sys.argv[1:])
