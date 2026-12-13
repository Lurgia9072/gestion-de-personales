import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as md
from datetime import date
tareas=[("Análisis del problema y diagnóstico SEPTE","2026-09-07",7,"#6366f1"),
("Definición de objetivos y alcance","2026-09-14",5,"#6366f1"),
("Diseño de BD y arquitectura","2026-09-21",7,"#0ea5e9"),
("Backend: entidades y repositorios (JPA, Lombok)","2026-09-28",10,"#0ea5e9"),
("Servicio REST de login + Spring Security/BCrypt","2026-10-08",7,"#0ea5e9"),
("Pruebas de la capa de acceso a datos","2026-10-15",6,"#f59e0b"),
("Avance del proyecto 50% (Sesión 11)","2026-10-21",1,"#ef4444"),
("API REST empleados y cargos (GET/POST/PUT/DELETE)","2026-10-22",10,"#0ea5e9"),
("Frontend Angular: login, empleados, cargos","2026-11-02",14,"#22c55e"),
("Mensajes, animaciones y UI","2026-11-16",6,"#22c55e"),
("Pruebas integrales y corrección","2026-11-23",6,"#f59e0b"),
("Informe final, presentación y video","2026-11-30",8,"#a855f7"),
("Sustentación final (Sesión 13)","2026-12-09",1,"#ef4444")]
fig,ax=plt.subplots(figsize=(11,5.2))
for i,(t,s,d,c) in enumerate(tareas):
    ax.barh(i,d,left=md.date2num(date.fromisoformat(s)),color=c,height=.55)
ax.set_yticks(range(len(tareas))); ax.set_yticklabels([t[0] for t in tareas],fontsize=9); ax.invert_yaxis()
ax.xaxis_date(); ax.xaxis.set_major_locator(md.WeekdayLocator(byweekday=0)); ax.xaxis.set_major_formatter(md.DateFormatter('%d/%m'))
plt.xticks(fontsize=8); ax.grid(axis='x',color='#e2e8f0'); ax.set_axisbelow(True)
for s in ['top','right','left']: ax.spines[s].set_visible(False)
ax.set_title('Cronograma del proyecto "Gestión de Personales" (2026-II)',fontsize=12,fontweight='bold',loc='left')
plt.tight_layout(); plt.savefig('cronograma.png',dpi=170)
fig,ax=plt.subplots(figsize=(7,3.4))
cats=['Total nacional','Área urbana*','Área rural*']; vals=[70.9,65.6,94.3]
b=ax.bar(cats,vals,color=['#4f46e5','#0ea5e9','#94a3b8'],width=.55)
for r,v in zip(b,vals): ax.text(r.get_x()+r.get_width()/2,v+1.5,f'{v:.1f}%'.replace('.',','),ha='center',fontweight='bold')
ax.set_ylim(0,105); ax.set_ylabel('% de la población ocupada')
for s in ['top','right']: ax.spines[s].set_visible(False)
ax.set_title('Perú: tasa de empleo informal, 2024',fontsize=11,fontweight='bold',loc='left')
fig.text(.01,.01,'Fuente: INEI (EPEN/ENAHO). *Periodo jul. 2023 – jun. 2024.',fontsize=7.5,color='#475569')
plt.tight_layout(rect=(0,.04,1,1)); plt.savefig('grafico_informalidad.png',dpi=170)
fig,ax=plt.subplots(figsize=(7,2.6))
vals=[99.1,0.9]; cats=['Micro y pequeñas empresas','Medianas y grandes empresas']
b=ax.barh(cats,vals,color=['#4f46e5','#94a3b8'],height=.5)
for r,v in zip(b,vals): ax.text(v+1,r.get_y()+r.get_height()/2,f'{v:.1f}%'.replace('.',','),va='center',fontweight='bold')
ax.set_xlim(0,112); ax.invert_yaxis(); ax.set_xlabel('% del total de empresas formales (2 346 592)')
for sp in ['top','right']: ax.spines[sp].set_visible(False)
ax.set_title('Perú: empresas formales por tamaño, 2024',fontsize=11,fontweight='bold',loc='left')
fig.text(.01,.01,'Fuente: PRODUCE (2025).',fontsize=7.5,color='#475569')
plt.tight_layout(rect=(0,.05,1,1)); plt.savefig('grafico_empresas.png',dpi=170)
