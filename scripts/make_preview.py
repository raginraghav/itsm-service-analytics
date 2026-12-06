# Renders docs/preview.png from the CSVs in /data. Run from the repo root.
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
f=pd.read_csv("data/fact_ticket.csv",parse_dates=["opened_at"])
s=pd.read_csv("data/dim_service.csv")
f=f.merge(s,on="service_key")
c=f[f.status=="Closed"]

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,"axes.spines.right":False})
fig=plt.figure(figsize=(12,6.6),facecolor="#fbfaf7")
fig.suptitle("ITSM Service Overview  ·  synthetic data, 2025",x=0.04,ha="left",fontsize=15,fontweight="bold",color="#1c1f24")
kpis=[("Tickets opened",f"{len(f):,}"),("Open backlog",f"{(f.status!='Closed').sum():,}"),
      ("Response SLA",f"{f.response_sla_met.mean():.0%}"),("Resolution SLA",f"{c.resolution_sla_met.mean():.0%}"),
      ("Avg CSAT",f"{c.csat_score.mean():.1f} / 5")]
for i,(k,v) in enumerate(kpis):
    ax=fig.add_axes([0.04+i*0.19,0.74,0.17,0.13]);ax.axis("off")
    ax.add_patch(plt.Rectangle((0,0),1,1,transform=ax.transAxes,fc="white",ec="#e3e5e8"))
    ax.text(0.08,0.62,v,fontsize=20,fontweight="bold",color="#1c1f24",transform=ax.transAxes)
    ax.text(0.08,0.2,k,fontsize=10,color="#5b6270",transform=ax.transAxes)
m=c.groupby(c.opened_at.dt.to_period("M")).resolution_sla_met.mean()
ax1=fig.add_axes([0.05,0.1,0.42,0.52],facecolor="#fbfaf7")
ax1.plot(m.index.strftime("%b"),m.values*100,color="#c2410c",lw=2.4,marker="o")
ax1.axhline(85,ls="--",color="#5b6270",lw=1);ax1.text(0.2,85.6,"Target 85%",color="#5b6270",fontsize=9)
ax1.set_ylim(60,100);ax1.set_title("Resolution SLA % by month",loc="left",fontweight="bold")
r=c.groupby("reassignment_count").agg(sla=("resolution_sla_met","mean"))
ax2=fig.add_axes([0.56,0.1,0.4,0.52],facecolor="#fbfaf7")
ax2.bar(r.index.astype(str),r.sla*100,color=["#c2410c" if i==0 else "#f4b48c" for i in range(len(r))])
for x,y in zip(r.index.astype(str),r.sla*100): ax2.text(x,y+1,f"{y:.0f}%",ha="center",fontsize=9)
ax2.set_ylim(0,100);ax2.set_xlabel("Reassignments");ax2.set_title("Each hand-off lowers Resolution SLA %",loc="left",fontweight="bold")
fig.savefig("docs/preview.png",dpi=130,facecolor=fig.get_facecolor())
