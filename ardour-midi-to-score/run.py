import mido
from pathlib import Path


def csound_named_instance(name, channel, note):
    instance = channel * 128 + note
    return f'{name}.{instance:05d}'


directory_path = Path.cwd()
midi_files = list(directory_path.glob('*.mid'))

instrument_number = 1
instruments = {}
csound_events = []

for midi_file in midi_files:
    mid = mido.MidiFile(midi_file)

    instrument_name = midi_file.stem.replace('session_', '')

    if instrument_name not in instruments.keys():
        instruments[instrument_name] = instrument_number
        instrument_number += 1

    absolute_ticks = 0

    for track in mid.tracks:
        absolute_ticks = 0

        for msg in track:
            absolute_ticks += msg.time

            if msg.type == 'note_on' or msg.type == 'note_off':
                beat_time = absolute_ticks / mid.ticks_per_beat

                instr_id = csound_named_instance(instruments[instrument_name], msg.channel, msg.note)

                csound_event = {
                        'instrument_name': instrument_name,
                        'instrument_number': instruments[instrument_name],
                        'instr_id': instr_id,
                        'type': msg.type,
                        'time': beat_time,
                        'note': msg.note,
                        'velocity': msg.velocity,
                        }

                csound_events.append(csound_event)


for instrument_name in instruments.keys():
    instrument_number = instruments[instrument_name]
    print (f'; {instrument_name} {instrument_number}')


for csound_event in csound_events:
    event_type = csound_event['type']
    instr_id = csound_event['instr_id']
    time = csound_event['time']
    note = csound_event['note']
    velocity = csound_event['velocity']

    if event_type == 'note_on':
        print(f'i {instr_id} {time} -1 {note} {velocity}')

    if event_type == 'note_off':
        print(f'i -{instr_id} {time} 0 {note} 0')
