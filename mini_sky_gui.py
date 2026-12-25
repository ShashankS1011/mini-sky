"""Minimal local preview UI: no desktop automation, no network, no file I/O."""
from threading import Event,Thread
from queue import Queue,Empty
from preview.session import PreviewSession,standalone_stop
from preview.mock import FIXTURE_NAMES,fixture_provider
import json

class PreviewUIController:
    """Headless-testable GUI controller; STOP invalidates pending display."""
    def __init__(self):
        self.session=PreviewSession();self.queue=Queue();self.generation=0;self.running=False;self._pending_stop=None
    def stop(self):
        self.generation+=1
        if self._pending_stop is not None:self._pending_stop.set()
        self.session.stop()
    def submit(self,raw,fixture="none",context="empty"):
        if standalone_stop(raw):self.stop();return "stopped"
        if self.running:return "busy"
        provider=None if fixture=="none" else fixture_provider(fixture)
        self.generation+=1;generation=self.generation;self.running=True
        token=Event();self._pending_stop=token
        # Capture one task. No external calls, no GUI backend for desktop.
        def work():
            out=self.session.submit(raw,provider,context=context,cancel_event=token)
            self.queue.put((generation,out))
        Thread(target=work,daemon=True).start()
        return "submitted"
    def poll(self):
        try:g,out=self.queue.get_nowait()
        except Empty:return None
        self.running=False;self._pending_stop=None
        if g!=self.generation:
            return {"status":"cancelled","reason":"display_cancelled","dispatch_count":0,
                    "scope_issued":False,"execution_allowed":False,"semantic_verified":False}
        return out

def main():
    import tkinter as tk
    from tkinter import ttk
    ctl=PreviewUIController()
    root=tk.Tk();root.title("MINI SKY 0.3 · Vista previa local")
    root.geometry("750x600");root.minsize(650,520);root.configure(bg="#0c1828");root.option_add("*Font",("Segoe UI",11))
    panel=tk.Frame(root,bg="#142940",padx=22,pady=18);panel.pack(fill="both",expand=True,padx=18,pady=18)
    tk.Label(panel,text="MINI SKY 0.3",fg="#83ede3",bg="#142940",font=("Segoe UI",18,"bold")).pack(anchor="w")
    tk.Label(panel,text="UNA PROPUESTA TIPADA · SIN IA CONECTADA · 0 ACCIONES",fg="#b6d0e4",bg="#142940").pack(anchor="w",pady=(4,14))
    tk.Label(panel,text="Escribe una orden ficticia. Puedes escoger una respuesta mock explícita; no interpreta la frase. No escribas información sensible.",fg="#e8f3ff",bg="#142940",wraplength=670,justify="left").pack(anchor="w")
    inp=tk.Text(panel,height=3,bg="#0a1b2e",fg="#e8f4ff",insertbackground="white",relief="flat",wrap="word")
    inp.pack(fill="x",pady=(8,12));inp.insert("1.0","MINI SKY, escribí Hola en el Bloc de notas y seleccioná todo")
    line=tk.Frame(panel,bg="#142940");line.pack(fill="x",pady=(0,8))
    fixture=tk.StringVar(value="none");context=tk.StringVar(value="empty")
    ttk.Combobox(line,textvariable=fixture,values=("none",*FIXTURE_NAMES),state="readonly",width=24).pack(side="left",padx=(0,8))
    ttk.Combobox(line,textvariable=context,values=("empty","notepad_with_text"),state="readonly",width=20).pack(side="left")
    status=tk.StringVar(value="En espera. Sin proveedor semántico.")
    tk.Label(panel,textvariable=status,bg="#142940",fg="#80e5dc",anchor="w",justify="left",wraplength=670).pack(fill="x",pady=(10,5))
    result=tk.Text(panel,height=11,bg="#0a1b2e",fg="#dbeafb",relief="flat",wrap="word",state="disabled")
    result.pack(fill="both",expand=True,pady=(4,8))
    controls=tk.Frame(panel,bg="#142940");controls.pack(fill="x")
    def show(data):
        result.configure(state="normal");result.delete("1.0","end")
        result.insert("1.0",json.dumps(data,ensure_ascii=False,indent=2));result.configure(state="disabled")
    def stop():
        ctl.stop();status.set("STOP local. Propuesta pendiente descartada; cero acciones.")
        show({"status":"cancelled","scope_issued":False,"dispatch_count":0})
    def submit():
        raw=inp.get("1.0","end-1c")
        state=ctl.submit(raw,fixture.get(),context.get())
        if state=="stopped":stop()
        elif state=="busy":status.set("Una vista previa en marcha. Usa STOP para cancelar.")
        else:status.set("Validando propuesta ficticia...")
    def poll():
        r=ctl.poll()
        if r is not None:
            show(r);status.set("Resultado: "+r["status"]+" · sin acciones, semántica no verificada.")
        root.after(40,poll)
    tk.Button(controls,text="Vista previa",command=submit,bg="#65ced8",fg="#0b2230",relief="flat",padx=16,pady=9).pack(side="left")
    tk.Button(controls,text="STOP",command=stop,bg="#8b3049",fg="white",relief="flat",padx=20,pady=9).pack(side="right")
    root.bind("<Escape>",lambda _:stop());root.protocol("WM_DELETE_WINDOW",lambda:(ctl.stop(),root.destroy()))
    root.after(40,poll);root.mainloop()
if __name__=="__main__":main()
