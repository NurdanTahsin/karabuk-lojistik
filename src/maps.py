import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ink='#172942'
route=['#1749B1','#C3263D']

def render(F,out,date):
    for code,name,title,extent,scale in [
        ('O','genel','OSB bağlantısından Bartın yönüne',(465000,480000,4552450,4567450),2000),
        ('K','karsilastirma','KARDEMİR çevresinden Bartın yönüne',(466950,477200,4557850,4568100),1000)]:
        fig=plt.figure(figsize=(8.5,10.6),facecolor='white')
        ax=fig.add_axes([.045,.159,.91,.73],facecolor='#F6F7F9')
        ax.set_xticks([]);ax.set_yticks([])
        for sp in ax.spines.values():sp.set_color('#c6d2d4')
        def draw(df,c,w=0,z=1,**kw):
            df.plot(ax=ax,color=c,linewidth=w,zorder=z,**kw)
        draw(F['orman'],'#dcead8')
        draw(F['konut'],'#EBDCC2')
        draw(F['sanayi'],'#B6BCD3')
        draw(F['yollar'],'#c9cdc9',.42,2)
        draw(F['yollar'].query('aday == 1'),'#a1aaa8',1,2)
        draw(F['su'],'#51B9CD',1.35,3)
        draw(F['ray'],'#6b7180',.6,3,linestyle='dashed')
        draw(F['hassas_alan'],'#8042A0',0,4,alpha=.78)
        draw(F['hassas_nokta'],'#8042A0',0,4,markersize=11)
        rows=F['rotalar'].query('senaryo==@code')
        draw(rows,'white',5.5,5)
        handles=[]
        for j,(_,r) in enumerate(rows.iterrows()):
            style='solid' if j==0 else (0,(4,2))
            draw(rows[rows.rota==r.rota],route[j],3,6+j,linestyle=style)
            label=r.rota+'  '+['78-04','D030 / D755'][j]+'   '+f'{r.km:.2f}'.replace('.',',')+' km'
            handles.append(Line2D([],[],color=route[j],lw=3,ls=style,label=label))
        common=rows.iloc[0].geometry.intersection(rows.iloc[1].geometry)
        for part in common.geoms:
            if part.geom_type=='LineString': ax.plot(*part.xy,color='#43526A',linewidth=3,zorder=7.1)
        ax.set_xlabel('');ax.set_ylabel('');ax.set_xlim(*extent[:2]);ax.set_ylim(*extent[2:])
        for _,r in F['uclar'].iterrows():
            if r.kod not in ('B',code):continue
            x,y=r.geometry.coords[0]
            ax.text(x,y,r.kod,ha='center',va='center',fontsize=10,color='white',weight='bold',
                    bbox=dict(boxstyle='circle,pad=.4',fc=ink,ec='white',lw=1.4),zorder=9)
        for x,y,t in [(468450,4558870,'KARDEMİR'),(469140,4553750,'OSB'),(468250,4560950,'Karabük'),
                      (475110,4566400,'Safranbolu'),(474840,4564410,'D755'),(472500,4565060,'78-04'),
                      (473300,4562480,'D030'),(470580,4558160,'D755')]:
            if extent[0]<x<extent[1] and extent[2]<y<extent[3]:
                ax.text(x,y,t,fontsize=8.5,ha='center',color=ink,weight='bold',bbox=dict(fc='white',alpha=.85,ec='none',pad=2),zorder=8)
        ax.text(.05,.94,'N\n▲',ha='center',va='center',transform=ax.transAxes,color=ink,fontsize=12,weight='bold',zorder=10)
        x=extent[1]-.05*(extent[1]-extent[0])-scale
        y=extent[2]+.05*(extent[3]-extent[2])
        ax.plot([x,x+scale],[y,y],lw=3,color=ink,zorder=9)
        ax.annotate(str(scale//1000)+' km',(x+scale/2,y),xytext=(0,6),textcoords='offset points',ha='center',zorder=9)
        fig.text(.046,.954,'KARABÜK    /    SANAYİ VE LOJİSTİK                                         CBS   •   ÖN ETÜT',size=10,weight='bold',color=route[0])
        fig.text(.045,.91,title,weight='bold',size=19,color=ink)
        handles += [Line2D([],[],marker='s',lw=0,color=c,label=l,markersize=9) for c,l in
                    [('#EBDCC2','Konut'),('#B6BCD3','Sanayi'),('#8042A0','Eğitim / sağlık'),('#dcead8','Orman')]]
        handles += [Line2D([],[],color='#51B9CD',label='Akarsu'),Line2D([],[],color='#6b7180',ls='--',label='Demiryolu')]
        fig.legend(handles=handles,ncol=4,loc='center',bbox_to_anchor=(.5,.121),frameon=False,fontsize=9)
        fig.text(.045,.074,code+' = başlangıç    B = varış    •    Koyu gri ortak kesimi, ince gri çizgiler yol ağını gösterir.',size=9,color=ink)
        fig.text(.045,.053,'Senaryo noktaları tesis kapısı olarak doğrulanmadı. Ağır taşıt izinleri bilinmiyor.',size=9,color=ink)
        fig.text(.045,.029,'© OpenStreetMap contributors • openstreetmap.org/copyright • '+date+' • WGS 84 / UTM 36N (EPSG:32636)',size=8,color=ink)
        fig.savefig(out/(name+'.png'),dpi=175)
        plt.close(fig)
