"""Validate candle geometry and analyze in inverted image coordinates."""
from analysis import analyze


def analyze_screen(bars,height,width):
    if type(height) is not int or not 1<=height<=5000 or not 12<=len(bars)<=2000:
        raise ValueError('Use a closer view with at least 12 clearly separated candles.')
    rows=[]
    prev=-1
    for i,bar in enumerate(bars):
        x,o,h,l,c=bar
        if not (prev<x<=5000 and 0<=h<=min(o,c)<=max(o,c)<=l<height):
            raise ValueError('Invalid candle coordinates.')
        rows.append([i,height-o,height-h,height-l,height-c,0])
        prev=x
    return analyze(rows,width,pixels=True)
