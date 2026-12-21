"""Close-confirmed breakout study. All levels use the input coordinate scale."""
import statistics


def breakout(rows, events, *, pixels=False):
    """Evaluate bars using only data available at each close."""
    direction = 0
    ema = rows[0][4]
    breaks = {event['i']: event['side'] for event in events}
    signals = []
    ranges = []
    latest = None
    for i, row in enumerate(rows):
        close = row[4]
        direction = breaks.get(i, direction)
        ema += (close-ema)*2/21
        if i:
            previous = rows[i-1][4]
            ranges.append(max(row[2],previous)-min(row[3],previous))
        if i < 11:
            continue
        # In the absence of a confirmed structure break, show a watch level only.
        side = direction or (1 if close>=ema else -1)
        field, extreme = (2,max) if side>0 else (3,min)
        boundary = extreme(r[field] for r in rows[i-5:i])
        confirmed = (direction != 0 and side*(close-boundary)>0 and side*(close-ema)>0)
        if i != len(rows)-1 and not confirmed:
            continue
        risk = 1.5*statistics.mean(ranges[-14:])
        entry = close if confirmed else extreme(r[field] for r in rows[i-4:i+1])
        stop = entry-side*risk
        target = entry+side*2*risk
        if risk <= 0 or (not pixels and min(stop,target)<=0):
            latest = None
            continue
        latest = dict(i=i, side=side, confirmed=confirmed, structure=direction,
                      entry=entry, stop=stop, target=target, risk=risk,
                      ema=ema, boundary=boundary)
        if confirmed:
            signals.append(latest)
    return dict(plan=latest, trades=signals)
