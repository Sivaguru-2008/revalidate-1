"""One intervention per pair. Design is fixed before evaluating any predictions."""
from datetime import date, timedelta
from decimal import Decimal
from random import Random

# Five flips and five controls in every block, four examples per status.
DESIGN = [('A','SI'), ('B','IO'), ('C','OM'), ('D','MC'), ('F','CS'),
          ('H','SS'), ('E','II'), ('B','OO'), ('G','MM'), ('F','CC')]
MEASURES = {
    'train':[('cover','mm'),('pull force','kN'),('compressive strength','MPa'),('gap','mm')],
    'validation':[('anchor resistance','kN'),('sleeve depth','mm'),('bond strength','MPa')],
    'test':[('proof load','kN'),('seat travel','mm'),('contact stress','MPa'),('embedment','mm')],
    'forge':[('plate thickness','mm'),('grout strength','MPa'),('shear capacity','kN')]}
ALT = {'mm':('cm','0.1'), 'MPa':('kPa','1000'), 'kN':('N','1000')}


def families(split, blocks):
    idx = list(MEASURES).index(split)
    rng = Random(49216 + idx)
    ids = iter(rng.sample(range(10000+20000*idx,30000+20000*idx),blocks*10))
    for b in range(blocks):
        for category, goal in rng.sample(DESIGN,10):
            uid = next(ids)
            name, unit = rng.choice(MEASURES[split])
            sign = rng.choice([-1,1])
            n = rng.randint(18,85)
            delta = rng.choice([1,2,4])
            old = n - sign*rng.randint(2,7)
            if goal=='II' or rng.random()<.18:
                old = n
            start = date(2025,1,1) + timedelta(days=rng.randrange(520))
            zone, elsewhere = rng.sample(['East','West','Pier','Depot','Ramp','Bay'],2)
            asset, different = rng.sample([f"{k}{i}" for k in 'AKVTRJ' for i in range(10,99)],2)
            lot, foreign = (f"L{x}" for x in rng.sample(range(100,900),2))
            required = rng.choice([True,False])
            mu, ratio = rng.choice([(unit,'1'),ALT[unit]])
            def reading(v):
                return format(Decimal(v)*Decimal(ratio),'f')
            authority = rng.choice(['revision','clarification','equal'])
            other = n if authority=='equal' else n+sign*rng.choice([-3,0,3])
            effective = other if authority=='clarification' else n
            f = dict(asset=asset, target_asset=asset, zone=zone, target_zone=zone,
                     start=str(start),day=str(start+timedelta(days=rng.choice([0,1,10,60]))),
                     lot=lot,cert_lot=lot,cert_required=required,old=old,limit=n,other=other,
                     authority=authority, bound='minimum' if sign==1 else 'maximum',metric=name,
                     unit=unit,measured_unit=mu,value=reading(effective+sign*delta),
                     filing=rng.choice(['linen','slate','mint','sand']))
            for key in ['ir','rev','notice','test','cert','cl','spec']:
                f[key]=f'{key.upper()}-{uid}'
            change = {'filing':rng.choice(sorted({'linen','slate','mint','sand'}-{f['filing']}))}
            if goal=='SI':
                f['value']=reading(effective)
                change={'value':reading(effective-sign*delta)}
            elif goal=='IO':
                f['value']=reading(effective-sign*delta)
                change=rng.choice([{'target_asset':different},{'target_zone':elsewhere}])
            elif goal=='OM':
                f.update(day=str(start-timedelta(days=1)),value=None)
                change={'day':str(start)}
            elif goal in ('MC','CS','CC'):
                f.update(authority='equal',other=n+sign*delta,value=reading(n))
                if goal=='MC':
                    f.update(value=None)
                    change={'authority':'revision'}
                elif goal=='CS':
                    change={'authority':'revision'}
                else:
                    f.update(value=reading(n-sign*delta))
            elif goal=='SS':
                change={'value':reading(effective)}
            elif goal=='II':
                f.update(value=reading(n-sign*delta),authority='revision',other=n)
            elif goal=='OO':
                f.update(target_zone=elsewhere)
                if rng.choice([True,False]):
                    f.update(cert_lot=foreign,cert_required=True)
                change={'value':reading(effective-sign*delta)}
            elif goal=='MM':
                f.update(cert_required=True,cert_lot=foreign)
                change={'value':reading(effective-sign*delta)}
            # Optional certificates and unrelated exclusions can disagree too.
            if not f['cert_required'] and rng.random()<.48:
                f['cert_lot']=foreign
            if goal=='OO' and rng.random()<.5:
                f.update(authority='equal',other=n+sign)
            if goal=='CC' and rng.random()<.5:
                f.update(value=None)
            pair=[f,dict(f,**change)]
            assert len([k for k in f if pair[1][k]!=f[k]])==1
            rng.shuffle(pair)
            yield category, goal, pair, rng.randrange(6)
