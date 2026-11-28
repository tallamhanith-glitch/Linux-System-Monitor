import tkinter as tk
from tkinter import ttk
import subprocess, os, threading, queue, re, time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPT_DIR = os.path.join(BASE_DIR, "scripts")
REFRESH_INTERVAL = 2
result_queue = queue.Queue()

# COLORS
BG="#101418"; PANEL="#1b2229"; CARD="#202a33"; CARD2="#26313a"
GREEN="#00e676"; GREEN_DARK="#00c853"; WHITE="#ffffff"; GRAY="#9aa7b2"
BORDER="#303b45"; RED="#ff5252"; AMBER="#ffca28"; OUTPUT_BG="#0b0f12"

root=tk.Tk()
root.title("Linux System Monitor")
root.geometry("1280x850")
root.minsize(1050,740)
root.configure(bg=BG)

def label(parent, text, size=10, color=WHITE, bold=False, bg=None, **kw):
    return tk.Label(parent, text=text, font=("Arial",size,"bold" if bold else "normal"),
                    fg=color, bg=bg or parent.cget("bg"), **kw)

def script_run(script):
    try:
        path=os.path.join(SCRIPT_DIR,script)
        if not os.path.isfile(path):
            return "", f"ERROR: Script not found: {path}"
        p=subprocess.run(["bash",path],capture_output=True,text=True,timeout=30)
        return p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return "", "ERROR: Script timed out."
    except Exception as e:
        return "", str(e)

def val(pattern,out,default="N/A"):
    m=re.search(pattern,out,re.I)
    return m.group(1).strip() if m else default

def percent(s):
    m=re.search(r"([\d.]+)",str(s))
    return float(m.group(1)) if m else 0.0

def speed_num(s):
    m=re.search(r"([\d.]+)\s*(KB|MB|GB)?/s",str(s),re.I)
    if not m:return 0.0
    n=float(m.group(1)); unit=(m.group(2) or "KB").upper()
    return n*(1024 if unit=="MB" else 1024*1024 if unit=="GB" else 1)

# HEADER
header=tk.Frame(root,bg=BG); header.pack(fill="x",padx=24,pady=(18,8))
label(header,"LINUX SYSTEM MONITOR",27,GREEN,True).pack(anchor="w")
label(header,"Live graphical system monitoring • Embedded Linux • CA 2",11,GRAY).pack(anchor="w",pady=(4,0))
status=tk.Label(header,text="●  MONITOR ACTIVE",font=("Arial",10,"bold"),fg=GREEN,bg=BG)
status.place(relx=1,rely=.28,anchor="e")

# LIVE SUMMARY CARDS
top=tk.Frame(root,bg=BG); top.pack(fill="x",padx=24,pady=(12,14))
top_values={}
def top_card(title,initial,desc):
    f=tk.Frame(top,bg=CARD,highlightbackground=BORDER,highlightthickness=1)
    f.pack(side="left",fill="both",expand=True,padx=5)
    label(f,title,10,GRAY,True).pack(anchor="w",padx=14,pady=(12,4))
    v=label(f,initial,20,GREEN,True); v.pack(anchor="w",padx=14,pady=2)
    d=label(f,desc,9,GRAY); d.pack(anchor="w",padx=14,pady=(0,12))
    top_values[title]=(v,d)
top_card("CPU","--","Loading cores")
top_card("MEMORY","--","Loading RAM")
top_card("DISK","--","Loading storage")
top_card("NETWORK","--","Download / upload")

# MAIN LAYOUT
main=tk.Frame(root,bg=BG); main.pack(fill="both",expand=True,padx=24,pady=(0,8))
sidebar=tk.Frame(main,bg=PANEL,width=215); sidebar.pack(side="left",fill="y",padx=(0,12)); sidebar.pack_propagate(False)
label(sidebar,"MONITORING MENU",12,GREEN,True).pack(pady=(18,12))
tk.Frame(sidebar,bg=BORDER,height=1).pack(fill="x",padx=14,pady=(0,12))
right=tk.Frame(main,bg=PANEL); right.pack(side="right",fill="both",expand=True)
navhead=tk.Frame(right,bg=PANEL); navhead.pack(fill="x",padx=18,pady=(14,10))
page_title=label(navhead,"PROJECT OVERVIEW",13,GREEN,True); page_title.pack(side="left")
home_btn=tk.Button(navhead,text="⌂ HOME",command=lambda:show_page("HOME"),bg=CARD2,fg=WHITE,
                   activebackground=GREEN,relief="flat",font=("Arial",9,"bold"),cursor="hand2")
home_btn.pack(side="right")
tk.Frame(right,bg=BORDER,height=1).pack(fill="x",padx=18)
content=tk.Frame(right,bg=PANEL); content.pack(fill="both",expand=True,padx=18,pady=14)

current_page=["HOME"]
cpu_live=[]; mem_live=[]; disk_live=[]; net_live=[]
process_live=[]; sys_live=[]
cpu_graph_add=None; mem_graph_add=None; disk_graph_add=None
net_dl_add=None; net_ul_add=None
latest_outputs={}

def clear_content():
    for w in content.winfo_children(): w.destroy()

def panel(parent,title=None):
    f=tk.Frame(parent,bg=CARD,highlightbackground=BORDER,highlightthickness=1)
    if title: label(f,title,11,GRAY,True,bg=CARD).pack(anchor="w",padx=12,pady=(10,4))
    return f

def metric_card(parent,title,value,subtitle=""):
    f=tk.Frame(parent,bg=CARD,highlightbackground=BORDER,highlightthickness=1)
    label(f,title,10,GRAY,True,bg=CARD).pack(anchor="w",padx=12,pady=(10,3))
    v=label(f,value,18,GREEN,True,bg=CARD); v.pack(anchor="w",padx=12,pady=2)
    sub=label(f,subtitle,9,GRAY,bg=CARD); sub.pack(anchor="w",padx=12,pady=(2,10))
    return v,sub

def gauge(parent,title,size=190):
    c=tk.Canvas(parent,width=size,height=size,bg=CARD,highlightthickness=0)
    c.pack(padx=8,pady=6)
    c.create_arc(14,14,size-14,size-14,start=135,extent=270,style="arc",outline=BORDER,width=16)
    arc=c.create_arc(14,14,size-14,size-14,start=135,extent=0,style="arc",outline=GREEN,width=16)
    valtext=c.create_text(size/2,size/2-4,text="0%",fill=WHITE,font=("Arial",23,"bold"))
    c.create_text(size/2,size/2+28,text=title,fill=GRAY,font=("Arial",10,"bold"))
    def setv(v):
        n=max(0,min(100,percent(v)))
        c.itemconfig(arc,extent=270*n/100,outline=RED if n>=90 else AMBER if n>=75 else GREEN)
        c.itemconfig(valtext,text=f"{n:.0f}%")
    return c,setv

def graph(parent,title,max_points=45,dynamic_scale=False,unit_label=""):
    f=panel(parent,title); f.pack(fill="both",expand=True)
    cv=tk.Canvas(f,bg=OUTPUT_BG,highlightthickness=0,height=190)
    cv.pack(fill="both",expand=True,padx=10,pady=10)
    data=[]
    def draw():
        cv.delete("all"); w=max(cv.winfo_width(),300); h=max(cv.winfo_height(),150)
        scale = 100
        if dynamic_scale:
            peak=max(data) if data else 0
            scale=max(1, peak * 1.25)
        for i in range(5):
            y=15+i*(h-30)/4
            cv.create_line(35,y,w-10,y,fill="#26313a")
            axis_value=scale*(1-i/4)
            cv.create_text(25,y,text=f"{axis_value:.0f}",fill=GRAY,font=("Arial",8),anchor="e")
        if len(data)>0:
            pts=[]
            for i,v in enumerate(data):
                x=35+i*(w-50)/(max_points-1)
                y=15+(h-30)*(1-max(0,min(scale,v))/scale)
                pts.extend((x,y))
            if len(pts)>=4:
                cv.create_line(*pts,fill=GREEN,width=2,smooth=True)
            cv.create_oval(pts[-2]-3,pts[-1]-3,pts[-2]+3,pts[-1]+3,fill=GREEN,outline="")
    def add(v):
        try:data.append(max(0,min(100,float(v))))
        except:data.append(0)
        if len(data)>max_points:data.pop(0)
        draw()
    cv.bind("<Configure>",lambda e:draw())
    return add,cv

def info_detail(title,lines):
    clear_content()
    label(content,title,18,GREEN,True).pack(anchor="w",pady=(5,12))
    for line in lines:
        f=tk.Frame(content,bg=CARD,highlightbackground=BORDER,highlightthickness=1)
        f.pack(fill="x",pady=5)
        label(f,"DETAIL",9,GRAY,True,bg=CARD).pack(anchor="w",padx=12,pady=(8,2))
        label(f,line,12,WHITE,bg=CARD,wraplength=760,justify="left").pack(anchor="w",padx=12,pady=(2,10))
    tk.Button(content,text="← BACK TO HOME",command=lambda:show_page("HOME"),bg=CARD2,fg=WHITE,
              activebackground=GREEN,relief="flat",font=("Arial",9,"bold"),cursor="hand2").pack(pady=12)

def make_home():
    label(content,"LINUX SYSTEM MONITOR",18,GREEN,True).pack(pady=(4,2))
    label(content,"EMBEDDED LINUX  •  CA 2",10,GRAY).pack(pady=(0,10))
    grid=tk.Frame(content,bg=PANEL); grid.pack(fill="both",expand=True)
    grid.columnconfigure(0,weight=1); grid.columnconfigure(1,weight=1)
    grid.rowconfigure(0,weight=1); grid.rowconfigure(1,weight=1)
    infos=[
      ("COURSE DETAILS","ECE 084","Embedded Linux",["Course Code: ECE 084","Course Name: Embedded Linux"]),
      ("SUBMITTED TO","Faculty","Dr. Swapnil Bagwari",["Submitted To: Dr. Swapnil Bagwari"]),
      ("TEAM MEMBERS","3 Members","Project Team",["Hanith Mani Sriram T","Ganesh Venkata Sairam V","Sree Gopi Sai Nadh K"]),
      ("PROJECT","CA 2","Linux System Monitor",["CA 2","Linux System Monitor","PROJECT SUMMARY","This project monitors a Linux computer's system resources in real time, including CPU usage, memory consumption, disk storage, running processes, and network activity through Bash scripts and a graphical interface."])
    ]
    for idx,(title,value,desc,details) in enumerate(infos):
        r,c=divmod(idx,2)
        card=tk.Frame(grid,bg=CARD,highlightbackground=BORDER,highlightthickness=1,cursor="hand2")
        card.grid(row=r,column=c,sticky="nsew",padx=6,pady=6)
        accent=tk.Frame(card,bg=GREEN,width=4); accent.pack(side="left",fill="y")
        inner=tk.Frame(card,bg=CARD); inner.pack(fill="both",expand=True,padx=12,pady=12)
        label(inner,title,10,GRAY,True,bg=CARD).pack(anchor="w")
        label(inner,value,15,GREEN,True,bg=CARD).pack(anchor="w",pady=(8,3))
        label(inner,desc,10,WHITE,bg=CARD).pack(anchor="w")
        label(inner,"Click to open details  →",9,GRAY,bg=CARD).pack(anchor="w",pady=(7,0))
        def enter(e,card=card,inner=inner):card.configure(highlightbackground=GREEN);inner.configure(bg=CARD2)
        def leave(e,card=card,inner=inner):card.configure(highlightbackground=BORDER);inner.configure(bg=CARD)
        def click(e,t=title,d=details):info_detail(t,d)
        for w in (card,accent,inner,*inner.winfo_children()):
            w.bind("<Button-1>",click); w.bind("<Enter>",enter); w.bind("<Leave>",leave)

def make_cpu():
    cpu_live.clear()
    row=tk.Frame(content,bg=PANEL); row.pack(fill="x")
    gbox=panel(row,"CPU UTILIZATION"); gbox.pack(side="left",fill="y",padx=(0,10))
    _,set_cpu=gauge(gbox,"CPU",size=200); cpu_live.append(set_cpu)
    info=tk.Frame(row,bg=PANEL); info.pack(side="left",fill="both",expand=True)
    cpu_usage,_=metric_card(info,"CURRENT LOAD","--","Processor utilization")
    cpu_cores,_=metric_card(info,"CPU CORES","--","Detected logical cores")
    cpu_live.extend([cpu_usage,cpu_cores])
    global cpu_graph_add
    cpu_graph_add,_=graph(content,"CPU USAGE HISTORY")

def make_memory():
    mem_live.clear()
    row=tk.Frame(content,bg=PANEL); row.pack(fill="x")
    box=panel(row,"MEMORY UTILIZATION"); box.pack(side="left",fill="y",padx=(0,10))
    _,set_mem=gauge(box,"RAM",size=200); mem_live.append(set_mem)
    cards=tk.Frame(row,bg=PANEL); cards.pack(fill="both",expand=True)
    mem_live.extend([metric_card(cards,"TOTAL RAM","--","Installed memory")[0],
                    metric_card(cards,"USED RAM","--","In use")[0],
                    metric_card(cards,"AVAILABLE RAM","--","Available")[0]])
    global mem_graph_add
    mem_graph_add,_=graph(content,"MEMORY USAGE HISTORY")

def make_disk():
    disk_live.clear()
    row=tk.Frame(content,bg=PANEL); row.pack(fill="x")
    box=panel(row,"STORAGE UTILIZATION"); box.pack(side="left",fill="y",padx=(0,10))
    _,set_disk=gauge(box,"DISK",size=200); disk_live.append(set_disk)
    cards=tk.Frame(row,bg=PANEL); cards.pack(fill="both",expand=True)
    disk_live.extend([metric_card(cards,"TOTAL STORAGE","--","Filesystem total")[0],
                     metric_card(cards,"USED STORAGE","--","Consumed")[0],
                     metric_card(cards,"FREE STORAGE","--","Remaining")[0]])
    disk_bar=tk.Canvas(content,height=48,bg=CARD,highlightthickness=0)
    disk_bar.pack(fill="x",pady=12); disk_live.append(disk_bar)

def make_network():
    net_live.clear()
    cards=tk.Frame(content,bg=PANEL); cards.pack(fill="x")
    net_live.extend([metric_card(cards,"DOWNLOAD","--","Current receive speed")[0],
                    metric_card(cards,"UPLOAD","--","Current transmit speed")[0]])
    global net_dl_add,net_ul_add
    net_dl_add,_=graph(content,"DOWNLOAD SPEED HISTORY",dynamic_scale=True,unit_label="KB/s")
    net_ul_add,_=graph(content,"UPLOAD SPEED HISTORY",dynamic_scale=True,unit_label="KB/s")

def make_process():
    process_live.clear()
    f=panel(content,"TOP PROCESSES"); f.pack(fill="both",expand=True)
    label(f,"Live process list from processes.sh",9,GRAY,bg=CARD).pack(anchor="w",padx=12,pady=(0,5))
    summary=label(f,"Waiting for process data...",9,GREEN,bg=CARD)
    summary.pack(anchor="w",padx=12,pady=(0,4))
    tree=ttk.Treeview(f,columns=("process","cpu","memory","details"),show="headings")
    style=ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview",background="#12171b",foreground=WHITE,fieldbackground="#12171b",rowheight=28)
    style.configure("Treeview.Heading",background=CARD2,foreground=GREEN,font=("Arial",9,"bold"))
    for col,title,width in [("process","PROCESS",220),("cpu","CPU",100),("memory","MEMORY",100),("details","DETAILS",450)]:
        tree.heading(col,text=title); tree.column(col,width=width,anchor="w")
    tree.pack(fill="both",expand=True,padx=10,pady=10)
    process_live.extend([tree,summary])

def make_system():
    sys_live.clear()
    label(content,"SYSTEM INFORMATION",17,GREEN,True).pack(anchor="w",pady=(0,12))
    frame=tk.Frame(content,bg=PANEL); frame.pack(fill="both",expand=True)
    sys_live.append(frame)

def show_page(name):
    clear_content()
    page_title.config(text="PROJECT OVERVIEW" if name=="HOME" else f"{name} MONITOR" if name!="SYSTEM" else "SYSTEM INFORMATION")
    current_page[0]=name
    if name=="HOME":make_home()
    elif name=="CPU":make_cpu()
    elif name=="MEMORY":make_memory()
    elif name=="DISK":make_disk()
    elif name=="PROCESS":make_process()
    elif name=="NETWORK":make_network()
    elif name=="SYSTEM":make_system()

# SIDEBAR NAVIGATION
nav_buttons={}
def monitor_click(name,button):
    for b in nav_buttons.values():b.config(bg=CARD2,fg=WHITE)
    button.config(bg=GREEN_DARK,fg=BG)
    show_page(name)
    if name in ("PROCESS","SYSTEM"):
        script="processes.sh" if name=="PROCESS" else "system.sh"
        threading.Thread(target=lambda:result_queue.put((name,script_run(script))),daemon=True).start()

def menu_button(name):
    b=tk.Button(sidebar,text=name,font=("Arial",10,"bold"),bg=CARD2,fg=WHITE,
                activebackground=GREEN,activeforeground=BG,relief="flat",height=2,cursor="hand2",
                command=lambda n=name:monitor_click(n,b))
    b.pack(fill="x",padx=14,pady=4);nav_buttons[name]=b
for n in ("CPU","MEMORY","DISK","PROCESS","NETWORK","SYSTEM"):menu_button(n)
tk.Frame(sidebar,bg=PANEL).pack(fill="both",expand=True)
tk.Button(sidebar,text="EXIT APPLICATION",font=("Arial",10,"bold"),bg="#8e1b1b",fg=WHITE,
          relief="flat",height=2,command=root.destroy).pack(fill="x",padx=14,pady=12)
label(sidebar,"LINUX SYSTEM MONITOR\nVersion 2.0",9,GRAY).pack(pady=(0,12))
label(root,"Monitoring powered by Linux commands and Bash scripts",9,GRAY).pack(anchor="w",padx=24,pady=(0,8))

def live_worker():
    while True:
        for script,name in [("cpu.sh","CPU"),("memory.sh","MEMORY"),("disk.sh","DISK"),("network.sh","NETWORK")]:
            out,err=script_run(script)
            if out:result_queue.put((name,out))
        time.sleep(REFRESH_INTERVAL)

def update_ui():
    try:
        while True:
            name,data=result_queue.get_nowait()
            if name in ("PROCESS","SYSTEM"):
                out,err=data
                if err and not out:
                    out=f"ERROR: {err}"
            else:
                out=data
            latest_outputs[name]=out

            if name=="CPU":
                usage=val(r"CPU Usage\s*:\s*([\d.]+%?)",out,"0%")
                cores=val(r"CPU Cores\s*:\s*(.+)",out,"N/A")
                top_values["CPU"][0].config(text=usage)
                top_values["CPU"][1].config(text=f"{cores} CPU cores")
                if current_page[0]=="CPU" and cpu_live:
                    cpu_live[0](usage);cpu_live[1].config(text=usage);cpu_live[2].config(text=cores)
                    if cpu_graph_add:cpu_graph_add(percent(usage))

            elif name=="MEMORY":
                total=val(r"Total Memory\s*:\s*(.+)",out)
                used=val(r"Used Memory\s*:\s*(.+)",out)
                avail=val(r"Available Memory\s*:\s*(.+)",out)
                usage=val(r"Memory Usage\s*:\s*([\d.]+%?)",out,"0%")
                top_values["MEMORY"][0].config(text=usage)
                top_values["MEMORY"][1].config(text=f"{used} used / {total} total")
                if current_page[0]=="MEMORY" and mem_live:
                    mem_live[0](usage);mem_live[1].config(text=total);mem_live[2].config(text=used);mem_live[3].config(text=avail)
                    if mem_graph_add:mem_graph_add(percent(usage))

            elif name=="DISK":
                total=val(r"Total Storage\s*:\s*(.+)",out)
                used=val(r"Used Storage\s*:\s*(.+)",out)
                avail=val(r"Available Storage\s*:\s*(.+)",out)
                usage=val(r"Disk Usage\s*:\s*([\d.]+%?)",out,"0%")
                top_values["DISK"][0].config(text=usage)
                top_values["DISK"][1].config(text=f"{used} used / {total} total")
                if current_page[0]=="DISK" and disk_live:
                    disk_live[0](usage);disk_live[1].config(text=total);disk_live[2].config(text=used);disk_live[3].config(text=avail)
                    bar=disk_live[4];bar.delete("all");w=max(bar.winfo_width(),400)
                    bar.create_rectangle(8,10,w-8,36,fill="#26313a",outline="")
                    bar.create_rectangle(8,10,8+(w-16)*percent(usage)/100,36,fill=GREEN,outline="")
                    bar.create_text(w/2,23,text=f"{usage} USED",fill=WHITE,font=("Arial",10,"bold"))
                    if disk_graph_add:disk_graph_add(percent(usage))

            elif name=="NETWORK":
                dl=val(r"Download Speed\s*:\s*(.+)",out,"0 KB/s")
                ul=val(r"Upload Speed\s*:\s*(.+)",out,"0 KB/s")
                top_values["NETWORK"][0].config(text=f"↓ {dl}")
                top_values["NETWORK"][1].config(text=f"↑ Upload: {ul}")
                if current_page[0]=="NETWORK" and net_live:
                    net_live[0].config(text=dl);net_live[1].config(text=ul)
                    if net_dl_add:net_dl_add(speed_num(dl))
                    if net_ul_add:net_ul_add(speed_num(ul))

            elif name=="PROCESS" and current_page[0]=="PROCESS" and process_live:
                tree,summary=process_live
                for item in tree.get_children():
                    tree.delete(item)
                total_count=running_count="?"
                for ln in out.splitlines():
                    if ln.startswith("TOTAL|"):
                        parts=ln.split("|")
                        if len(parts)>=3:
                            total_count,running_count=parts[1],parts[2]
                    elif ln.startswith("PROC|"):
                        parts=ln.split("|")
                        if len(parts)>=5:
                            # Expected format: PROC|PID|NAME|CPU%|MEM%
                            tree.insert("", "end",values=(parts[2],parts[3],parts[4],f"PID {parts[1]}"))
                summary.config(text=f"Total processes: {total_count}   •   Running: {running_count}")
                if out.startswith("ERROR:"):
                    summary.config(text=out,fg=RED)

            elif name=="SYSTEM" and current_page[0]=="SYSTEM" and sys_live:
                frame=sys_live[0]
                for w in frame.winfo_children():
                    w.destroy()
                if out.startswith("ERROR:"):
                    label(frame,out,11,RED,bg=PANEL).pack(anchor="w",padx=10,pady=10)
                else:
                    found=False
                    for ln in out.splitlines():
                        if ":" in ln:
                            k,v=ln.split(":",1)
                            if not k.strip() or not v.strip():continue
                            found=True
                            fcard=tk.Frame(frame,bg=CARD,highlightbackground=BORDER,highlightthickness=1)
                            fcard.pack(fill="x",pady=4)
                            label(fcard,k.strip(),10,GRAY,True,bg=CARD).pack(anchor="w",padx=12,pady=(8,2))
                            label(fcard,v.strip(),12,GREEN,True,bg=CARD,wraplength=700,justify="left").pack(anchor="w",padx=12,pady=(2,8))
                    if not found:
                        label(frame,"No system information received. Check system.sh output.",11,AMBER,bg=PANEL).pack(anchor="w",padx=10,pady=10)

    except queue.Empty:
        pass
    except Exception as e:
        # Keep the monitoring loop alive if a single update has a problem.
        print(f"GUI update error: {e}")
    root.after(400,update_ui)

# Start application
show_page("HOME")
threading.Thread(target=live_worker,daemon=True).start()
update_ui()
root.mainloop()
