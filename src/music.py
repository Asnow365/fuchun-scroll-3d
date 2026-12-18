"""《一棹入烟》 · One Oar into the Mist. Original miniature in D yu.

30 seconds. Reconstructs plucked silk, end-blown flute, a bowed bass,
and riverbank ambience from modes and filtered air, without samples.
"""
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write

SR = 48_000
length = 30 * SR
twopi = 2 * np.pi
rng = np.random.default_rng(1350)
clock = np.arange(length) / SR
bus = np.zeros((length, 2))


def seconds(duration):
    return np.arange(round(SR * duration)) / SR


def ramp(x):
    u = np.clip(x, 0., 1.)
    return u * u * (3. - 2. * u)


def fade(t, attack, release):
    return ramp(t / attack) * ramp((t[-1] - t) / release)


def air(t, low, high, order=2):
    b = butter(order, [low, high], fs=SR, output='sos', btype='bandpass')
    a = sosfilt(b, rng.standard_normal(len(t)))
    return a / (1.e-8 + np.std(a))


def add(when, y, pan):
    start = round(when * SR)
    n = min(len(y), length - start)
    angle = (pan + 1) * np.pi / 4
    for c, weight in enumerate([np.cos(angle), np.sin(angle)]):
        bus[start:start+n, c] += weight * y[:n]


def pitch(degree):
    octaves, step = divmod(degree, 5)
    # D, F, G, A, C with pure fourths, fifths and an open D octave
    return 146.83238 * 2 ** octaves * [1, 32/27, 4/3, 3/2, 16/9][step]


def string(at, degree, strength, bend=0, bell=False):
    f = pitch(degree)
    t = seconds(min(5., 3.2 + 110/f))
    movement = ramp((t - .18) / .39)
    shake = np.sin(twopi * (3.74 * t + .24 * t * t)) * ramp((t - .48) / .3)
    detune = .048 * np.exp(-t * 21.) + (movement * bend + .082 * shake) * bool(bend)
    phase = twopi * f * np.cumsum(2 ** (detune / 12)) / SR
    y = np.zeros_like(t)
    touch = rng.uniform(.142, .223)
    # A bridge-transmitted impulse and a darker, freely ringing second mode.
    for k in range(1, 5 if bell else 19):
        ratio = k * (1 + .000051 * (k*k - 1)) ** .5
        amp = np.sin(np.pi * touch * k) / (k**1.43 * np.sin(np.pi*touch))
        freq = ratio * f
        body = 1 + .28*np.exp(-((freq-297)/55)**2) + .2*np.exp(-((freq-517)/75)**2)
        damping = .58 + .0024*f + .109 * k + .0075 * k*k
        if bell:
            damping *= .49
            amp *= (.102 if k > 1 else 1.)
        y += body * amp * np.cos(phase*ratio + .1*k) * np.exp(-damping*t)
    # The drag of the stopping finger audibly follows the pitch bend.
    if bend:
        y += .010 * air(t, 430, 1740) * np.sin(np.pi*movement)
    nail = .082 * air(t, 1010, 4750) * np.exp(-95*t)
    y += nail + .127 * np.sin(twopi * 213 * t) * np.exp(-50*t)
    add(at, strength * y * fade(t, .0023, .42), .38 if bell else -.305)


def flute(start, phrase, level):
    # The phrase is a single column of air. Breath and pitch phase continue
    # across changes of fingering, including the very short ornamental notes.
    duration = sum(d for _, d in phrase)
    t = seconds(duration)
    envelope = fade(t, .18, .31)
    f = np.full_like(t, pitch(phrase[0][0]))
    step = 0.
    for idx, (note, dur) in enumerate(phrase):
        if idx:
            prev = pitch(phrase[idx - 1][0])
            slide = min(.116, dur * .23)
            f += (pitch(note)-prev) * ramp((t-step+.015)/slide)
            envelope *= 1 - .19 * np.exp(-((t-step)/.022)**2)
        step += dur
    breathe = air(t, 1.75, 6.8)
    vibrato = np.sin(twopi * (4.26*t + .1*t*t) + .11*breathe)
    cents = (1.85*breathe + vibrato*8.9*ramp((t-.23)/.45)
             - 33*np.exp(-t*17) - 24*ramp((t-duration+.23)/.25))
    phi = twopi * np.cumsum(f * 2**(cents/1200)) / SR
    pressure = (.79 + .165*np.sin(np.pi*t/duration) + .045*breathe)
    tone = (np.sin(phi) + .167*np.sin(2*phi+.71) + .114*np.sin(3*phi+.26)
            + .034*np.sin(4*phi+.51) + .022*np.sin(5*phi+1.7))
    jet = air(t, 810, 3230) * (.056 + .009*np.sin(phi))
    jet += .065 * air(t, 520, 1840) * (1. - envelope)
    add(start, level*pressure*(tone*envelope + jet*fade(t,.081,.227)), .223)


def swell(at, note, duration, level):
    t = seconds(duration)
    ph = twopi*pitch(note)*t
    for pan, detune in [(-.55, -.0023), (.64, .0035)]:
        phase = ph*(1+detune) + .018*np.sin(27*t)
        body = np.sin(phase) + .331*np.sin(2*phase+.21) + .147*np.sin(3*phase+.62)
        add(at, level * body * np.sin(np.pi*t/duration)**1.71, pan)


def bird(at, scale, pan, level):
    for gap, dur, path in [(0., .24, [1680, 2050, 2680, 2510, 2190]),
                           (.323, .153, [2310, 2230, 2010, 1810, 1760])]:
        t = seconds(dur)
        freq = np.interp(t/dur, [0,.18,.48,.69,1], path) + 31*np.sin(196*t)
        ph = twopi * scale * np.cumsum(freq) / SR
        add(at+gap, level*(np.sin(ph)+.09*np.sin(ph*2))*fade(t,.032,.075), pan)


def oar(at, pan, level):
    t = seconds(1.55)
    # Dip, paddle under load, then a broken trail of falling drops.
    attack = air(t, 144, 579) * np.exp(-11.4*t)
    wake = (.31*air(t, 231, 1250) + .154*air(t, 1000, 4210))
    wake *= (.91+.097*air(t,3,12)) * ramp((t-.035)/.39) * np.exp(-2.6*(t-.28))
    wood = np.sin(twopi * (254*t - 48*t*t)) * np.exp(-((t-.21)/.123)**2)
    add(at, level*(.58*attack + wake + .156*wood)*fade(t,.025,.26), pan)
    for dt in [.092,.142,.54,.589,.68,.749,.87,1.04]:
        t = seconds(.071)
        tone = rng.uniform(542,1460)
        drops = np.sin(twopi*tone*t*(1+2.7*t))*np.exp(-92*t)
        add(at+dt, level*rng.uniform(.16,.46)*drops*fade(t,.002,.017), pan-.072)


def record():
    # Opening ridge. The first melodic gesture is a rising fourth with a
    # delayed bend. Leave an unmetered breath before the boat enters.
    for event in [
        (.39,-5,.152), (.74,-2,.066), (1.42,0,.108), (1.92,2,.091,2),
        (3.82,3,.054), (4.44,1,.065), (5.07,0,.09,-2),
        (6.11,-3,.111), (6.35,0,.064), (6.78,3,.093), (7.42,4,.065,2),
        (8.29,3,.044), (8.54,1,.07), (9.16,-2,.103), (9.93,0,.072),
        (10.68,2,.091), (10.95,3,.064), (11.33,5,.094,-2),
        (12.84,1,.079), (13.31,0,.073), (13.94,-2,.1),
        # Pairs of strings and quicker ornaments as the bank opens up.
        (14.47,0,.069), (14.73,1,.059), (14.93,2,.077), (15.12,-4,.131),
        (15.23,-1,.076), (15.56,1,.085), (16.23,3,.061), (16.56,4,.072),
        (17.18,-3,.097), (17.41,0,.088), (17.94,2,.084,2),
        (18.87,4,.069), (19.18,3,.059), (19.34,4,.071), (19.6,5,.081),
        (19.82,-5,.132), (19.96,-2,.086), (20.19,1,.079), (21.16,3,.062,-2),
        (22.78,-1,.083), (23.36,2,.062),
        # Homeward. The final open D rings against its octave and the river.
        (24.28,-2,.118), (24.61,3,.057), (25.2,1,.072), (25.81,0,.088),
        (26.42,-1,.061,2), (27.42,-5,.119), (27.59,-2,.064), (27.91,0,.079),
    ]:
        string(*event)
    for onset, degree, gain in [(2.98,8,.035), (5.85,7,.039), (8.77,6,.031),
                                (12.16,8,.036), (16.95,9,.042), (20.52,10,.032),
                                (23.68,8,.032), (26.96,7,.029), (28.31,5,.041)]:
        string(onset, degree, gain, bell=True)
    for onset, notes, amp in [
        (2.46, [(5,.95),(4,.43),(3,1.24)], .055),
        (7.73, [(5,.55),(6,.33),(5,.64),(4,.27),(3,1.09)], .057),
        (11.67, [(4,.52),(5,.77),(7,.34),(6,.24),(5,1.01)], .059),
        (15.68, [(6,.62),(5,.37),(6,.59),(7,.21),(8,1.18)], .065),
        (19.32, [(8,.52),(9,.19),(10,1.04),(8,.57),(7,.84)], .073),
        (24.15, [(6,.44),(5,.64),(4,.36),(3,.82),(5,1.67)], .05),
    ]:
        flute(onset, notes, amp)
    for event in [(0,-5,5.41,.022), (5.79,-3,4.14,.014), (9.86,-2,4.44,.021),
                  (13.86,-4,4.67,.021), (17.43,-3,3.2,.021), (18.99,-5,5.2,.034),
                  (19.5,0,3.7,.017), (23.98,-2,4,.017), (26.62,-5,3.38,.016)]:
        swell(*event)

    # Reflections from the opposite cliff, with independently scattered tails.
    dry = bus.copy()
    for ch in (0, 1):
        for lag, amp in [(.052,.123), (.147,.086), (.243,.053), (.39,.031)]:
            n = round((lag+ch*.009)*SR)
            bus[n:,ch] += amp*dry[:-n,1-ch]
        t = seconds(3.45)
        ir = (air(t,198,3900)*np.exp(-3.82*t) + .78*air(t,116,1360)*np.exp(-2.85*t))
        ir *= ramp((t-.057)/.093)
        ir /= np.linalg.norm(ir)
        bus[:,ch] += .113 * fftconvolve(dry.mean(axis=1), ir)[:length]

    for e in [(.12,1.,-.61,.012), (1.03,.77,.42,.0057), (5.39,.93,.48,.009),
              (14.17,1.19,-.53,.0085), (22.75,.84,.66,.011), (23.28,.72,-.35,.006)]:
        bird(*e)
    for e in [(6.02,-.49,.041), (8.09,-.18,.029), (10.36,.153,.023),
              (12.72,.34,.018), (24.33,.31,.015), (27.96,-.33,.021)]:
        oar(*e)
    for ch in (0,1):
        ripple = 1 + .156*air(clock,.39,2.47)
        current = .00134*air(clock,125,624)+.00083*air(clock,742,2610)
        close = ramp((clock-4.8)/1.7)*ramp((15.8-clock)/1.48)
        bus[:,ch] += ripple * current * (1 + .64*close)
    bus[:] *= fade(clock,.23,1.16)[:,None]
    # Smooth crest reduction leaves headroom for MP4 encoding.
    master = np.tanh(3.36*bus)
    master *= .764 / np.max(np.abs(master))
    Path('demo').mkdir(exist_ok=True)
    write('demo/river.wav', SR, np.rint(master*32767).astype('<i2'))


if __name__ == '__main__':
    record()
