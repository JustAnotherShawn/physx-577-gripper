"""Create local simulation inputs from the original issue attachment. Assisted by Codex"""
from pathlib import Path
import csv, hashlib, re, sys, zipfile

here=Path(__file__).resolve().parent
attachment='96db0b382f107d68b068ca763c4edbbd92dd19778992f9748fdcec8ff65b1dec'
def digest(data):
    return hashlib.sha256(data).hexdigest()

def edit(text,name):
    # Each block replaces a zero-based half-open range of the input's original lines.
    parts=re.split(r'^@@ (\d+) (\d+) @@\n',(here/(name+'.edits')).read_text().replace('\r\n','\n'),flags=re.M)
    assert not parts[0]
    lines=text.splitlines(True)
    for i in range(len(parts)-3,0,-3):
        a,b,new=parts[i:i+3]
        lines[int(a):int(b)]=new.splitlines(True)
    return ''.join(lines)

def impact(scene):
    header,object_text=scene.split('    def Xform "Object"')
    world=header.split('    def Xform "Robot"')[0]
    template='    def Xform "Object"'+object_text.rsplit('}',1)[0]
    def actor(name,size,height):
        text=template.replace('"Object"',f'"{name}"').replace('(0, 0, 10)',f'(0, 0, {height})')
        if name=='Tip':
            text=text.replace('physics:mass = 1.24','physics:mass = 0.0265')
        pts=[(i*size[0],j*size[1],k*size[2]) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        text=re.sub(r'point3f\[\] points = \[.*\]', 'point3f[] points = '+str(pts),text)
        return text.replace('custom float physxCollision:restOffset = 0','custom float physxCollision:restOffset = 0\n            custom float physxCollision:contactOffset = 0.00055556')
    return world+actor('Tip',(.03825,.028,.01225),11)+actor('Object',(.151,.1065,.005),10)+'}\n'

def main(path,dest):
    if not __debug__:
        raise SystemExit('Run without -O')
    if digest(path.read_bytes())!=attachment:
        raise SystemExit('Use the original #577 issue attachment with the recorded SHA-256.')
    if dest.exists():
        raise SystemExit('Choose a new destination.')
    with zipfile.ZipFile(path) as z:
        src={Path(p).name:z.read(p).decode() for p in z.namelist()}
    records={r['suite']:r for r in csv.DictReader((here/'sources.csv').read_text().splitlines())}
    files={}
    for group,r in records.items():
        code=src['main.cpp']
        if group!='gripper':
            code=edit(code,'yaw' if group.startswith('yaw') else group)
        if group in ('impact','regression'):
            code=code.replace('\n','\r\n')
        cmake=edit(src['CMakeLists.txt'],'cmake')
        assert digest(code.encode())==r['source_sha256'] and digest(cmake.encode())==r['cmake_sha256']
        files[group+'/main.cpp']=code
        files[group+'/CMakeLists.txt']=cmake
    targets=list(csv.DictReader((here.parent/'targets.csv').read_text().splitlines()))
    assert len(targets)==16
    level=src['plate_10p00mm.usda']
    for row in targets:
        group,name=row['suite'],row['case']
        if group=='yaw':
            group,name='yaw'+name,'original_10'
        if group=='impact':
            data=impact(level)
        elif name=='original_9p999999':
            prefix,plate=level.split('    def Xform "Object"')
            assert plate.count(', 0.012)')==4
            data=prefix+'    def Xform "Object"'+plate.replace(', 0.012)',', 0.011999999)')
        elif name in ('original_9p99','original_10p01'):
            data=src['plate_'+name[9:]+'mm.usda']
        else:
            data=level
        assert digest(data.encode())==row['scene_sha256'],name
        files[group+'/'+name+'.usda']=data
    assert len(files)==26
    assert all((dest/p).resolve().is_relative_to(dest.resolve())for p in files)
    dest.mkdir()
    for path,text in files.items():
        p=dest/path
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(text.encode())
        assert digest(p.read_bytes())==digest(text.encode())
    print('16 matching scenes, five host sources and five build files restored and read back.')

if __name__=='__main__':
    if len(sys.argv)!=3:
        raise SystemExit('python3 -B fixtures/restore.py PATH_TO_ISSUE_ZIP NEW_DIRECTORY')
    main(Path(sys.argv[1]),Path(sys.argv[2]))
