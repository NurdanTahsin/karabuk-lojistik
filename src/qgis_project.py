"""QGIS 3 proje arşivini göreli GeoPackage bağlantılarıyla yaz."""
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
from uuid import uuid5,NAMESPACE_URL
from pyproj import CRS

def add(parent,tag,value=None,**attrs):
    x=ET.SubElement(parent,tag,{k:str(v) for k,v in attrs.items()})
    if value is not None:x.text=str(value)
    return x

def srs(parent):
    c=CRS.from_epsg(32636)
    e=add(parent,'spatialrefsys')
    for name,val in [('authid','EPSG:32636'),('srid',32636),('description',c.name),
                     ('wkt',c.to_wkt()),('proj4','+proj=utm +zone=36 +datum=WGS84 +units=m +no_defs'),
                     ('projectionacronym','utm'),('ellipsoidacronym','EPSG:7030'),('geographicflag','false')]:
        add(e,name,val)

def extent(parent,bounds):
    for tag,n in zip(['xmin','ymin','xmax','ymax'],bounds):add(parent,tag,n)

def style(parent,kind,color,width,dash,boundary=False):
    render=add(parent,'renderer-v2',type='singleSymbol',symbollevels=0)
    name={'Point':'marker','Line':'line','Polygon':'fill'}[kind]
    symbol=add(add(render,'symbols'),'symbol',name=0,type=name,alpha='1',clip_to_extent=1)
    layer=add(symbol,'layer',**{'class':'Simple'+name.capitalize(),'enabled':1,'locked':0,'pass':0})
    rgba=','.join(str(int(color[i:i+2],16)) for i in [1,3,5])+',255'
    options={'Line':{'line_color':rgba,'line_style':'dash' if dash else 'solid','line_width':width,
        'line_width_unit':'MM','capstyle':'round','joinstyle':'round'},
        'Polygon':{'color':rgba,'outline_style':'solid' if boundary else 'no','style':'no' if boundary else 'solid'},
        'Point':{'color':rgba,'size':width,'name':'circle','outline_color':'255,255,255,255','outline_width':.35}}[kind]
    opt=add(layer,'Option',type='Map')
    for k,v in options.items():add(opt,'Option',type='QString',name=k,value=v)

def make_project(folder,frames):
    root=ET.Element('qgis',version='3.34.0',projectname='Karabük lojistik atlası')
    add(root,'title','Karabük | Sanayi ve lojistik')
    srs(add(root,'projectCrs'))
    add(add(add(root,'properties'),'Paths'),'Absolute','false',type='bool')
    tree=add(root,'layer-tree-group',name='',checked='Qt::Checked',expanded=1)
    data=add(root,'projectlayers')
    used=[]
    def layer(parent,key,label,color,width,visible=True,where='',dash=False):
        h=key+'_'+str(uuid5(NAMESPACE_URL,label)).replace('-','_')
        source='./karabuk.gpkg|layername='+key+('|subset='+where if where else '')
        kind=frames[key].geometry.iloc[0].geom_type.replace('LineString','Line')
        add(parent,'layer-tree-layer',id=h,name=label,source=source,providerKey='ogr',expanded=0,
            checked='Qt::Checked' if visible else 'Qt::Unchecked')
        ml=add(data,'maplayer',type='vector',geometry=kind,autoRefreshEnabled=0,readOnly=1)
        extent(add(ml,'extent'),frames[key].total_bounds)
        add(ml,'id',h);add(ml,'datasource',source);add(ml,'layername',label)
        srs(add(ml,'srs'));add(ml,'provider','ogr',encoding='UTF-8')
        style(ml,kind,color,width,dash,boundary=key=='alan')
        used.append(h)
    layer(tree,'uclar','Başlangıçlar ve varış','#172942',4)
    for key,name in [('K','KARDEMİR çevresi'),('O','OSB bağlantısı')]:
        active=key=='K'
        group=add(tree,'layer-tree-group',name=name,checked='Qt::Checked' if active else 'Qt::Unchecked',expanded=1)
        layer(group,'ortak','Ortak yol · '+key,'#43526A',1.2,active,f"senaryo = '{key}'")
        for i,col in enumerate(['#1749B1','#C3263D']):
            layer(group,'rotalar',key+str(i)+(' · D030' if i else ' · 78-04'),col,1.15,
                  active,f"rota = '{key}{i}'",i==1)
    group=add(tree,'layer-tree-group',name='İnceleme katmanları',checked='Qt::Unchecked',expanded=0)
    for k,label,c,w in [('alan','Sorgu sınırı (alan)','#E5EBF4',0),('su_inceleme','Suya yakın kesimler','#199BAF',1.5),('yakin_kesimler','Yakınlık kesimleri','#8042A0',1),
        ('trafik_etiket','KGM temsili etiket konumları','#172942',3),('ag','Yönlü ağ','#455A76',.6),('ray','Demiryolu','#545675',.4)]:
        layer(group,k,label,c,w,False)
    base=add(tree,'layer-tree-group',name='Mevcut durum',checked='Qt::Checked',expanded=1)
    for k,label,c,w in [('hassas_nokta','Eğitim ve sağlık noktaları','#8042A0',2),('hassas_alan','Eğitim ve sağlık alanları','#A375B7',0),
                ('su','Akarsu','#51B9CD',.55),('yollar','Yollar','#BAC7DA',.22),('sanayi','Sanayi','#B6BCD3',0),
                ('konut','Konut','#EBDCC2',0),('orman','Orman','#DCEAD8',0)]:
        layer(base,k,label,c,w)
    canvas=add(root,'mapcanvas',name='theMapCanvas')
    add(canvas,'units','meters')
    srs(add(canvas,'destinationsrs'))
    bounds=(466900,4552400,477500,4567600)
    extent(add(canvas,'extent'),bounds)
    view=add(add(root,'ProjectViewSettings'),'DefaultViewExtent',
        **dict(zip(('xmin','ymin','xmax','ymax'),bounds)))
    srs(view)
    order=add(root,'layerorder')
    for h in used:add(order,'layer',id=h)
    ET.indent(root)
    with ZipFile(folder/'karabuk.qgz','w',ZIP_DEFLATED) as z:
        z.writestr('karabuk.qgs',ET.tostring(root,encoding='utf-8',xml_declaration=True))
