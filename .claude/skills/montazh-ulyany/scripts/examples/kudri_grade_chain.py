import json
def grade():
    G=json.load(open('grade/gains.json'))
    cm=','.join(f"colorchannelmixer=rr={r}:gg={g}:bb={b}:enable='between(t,{a},{e-0.0001})'" for a,e,r,g,b in G)
    return (f"format=gbrp,{cm},lut3d=file=grade/hair.cube:interp=tetrahedral,"
            "curves=master='0/0.012 0.2/0.19 0.5/0.505 0.8/0.81 1/0.985'")
