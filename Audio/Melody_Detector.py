import numpy as np
import time
import file_reader as files

game_melodies = files.extract_game_melodies("Audio/Melody_Data.csv") #sets game_melodies to the interpreted values form the csv file storing melodies

def determine_melody(note, recent_notes, current_melody, note_start_time, candidate_note, new_note_start_time, prev_frame_note):
  if recent_notes and note != "-": #if there are any recent notes, and a note is activly being sung
    local_recent_note = recent_notes[-1][0] % 12 #takes the most recent detected note, and scales it down to 1 octave
    if len(current_melody) > 25: #if the saved melody is getting too long
       current_melody = current_melody[1:] #removes the oldest value in the melody
    if len(current_melody) > 0: #if current melody contains any values
      if current_melody[-1][0] == local_recent_note or np.abs(recent_notes[-1][1] - current_melody[-1][2]) <= 20: #if the note has not changed
        current_melody[-1][1] = time.monotonic() - note_start_time #update the time the note has been held
        candidate_note = None
        new_note_start_time = None
      else:
        if candidate_note is None: #if there is no candidate note
          if prev_frame_note == local_recent_note: #if the previous frames note is the same as the current, ensures note is stable as it lasts for multiple frames
            candidate_note = local_recent_note #set candidate note
            new_note_start_time = time.monotonic() #set the start of this new note
            return current_melody, note_start_time, candidate_note, new_note_start_time, prev_frame_note 
          prev_frame_note = local_recent_note #runs if prev frame note was not equal to local_recent_note, essentially setting up the next iterations prev_frame_note
        if candidate_note == local_recent_note: #if the note is consistent
          if time.monotonic() - new_note_start_time > 0.1: #if it has lasted for a reasonable amount of time
            current_melody[-1][1] = time.monotonic() - note_start_time #updates the notes time held to ensure it is fully accurate
            melody_copy = list(current_melody) #creates a list version of current melody
            melody_copy.append(np.array([local_recent_note, 0, recent_notes[-1][1]], dtype = object)) #appends the note array to that local list copy
            current_melody = np.array(melody_copy, dtype = object) #sets current melody to the array version of the local list
            note_start_time = time.monotonic()
            new_note_start_time = None #resets new note start time
            candidate_note = None #resets candidate note
        else:
          candidate_note = None #resets candidate note
          new_note_start_time = None #resets new note start time
    else:
      melody_copy = list(current_melody) #creates a list version of current melody
      melody_copy.append(np.array([local_recent_note, 0, recent_notes[-1][1]], dtype = object)) #appends the note array to that local list copy
      current_melody = np.array(melody_copy, dtype = object) #sets current melody to the array version of the local list
      note_start_time = time.monotonic() #sets note start time
  return current_melody, note_start_time, candidate_note, new_note_start_time, prev_frame_note 

def determine_interval(melody):
  intervals = [] #defines an empty list to store intervals
  for i in range(1, len(melody)): #starts at 1 so it can compare indexes 1 and 0 for the first interval
    intervals.append(melody[i][0] - melody[i - 1][0]) #calculates the interval between the notes and adds it to the interval list
  return intervals

def determine_times(melody):
  times = [] #define an empty list to store times
  for i in range(len(melody)):
    times.append(melody[i][1]) #adds the time value from the input to times
  times = list(np.array(times) / sum(times)) #normalises times so it is a ratio between the time and total time
  return times

def check_melody(current_melody, run_check_melody, potential_melody):
  if run_check_melody == False: #prevents the loop running too many times, boosting performance slightly
    return current_melody, run_check_melody, potential_melody
  run_check_melody = False
  if len(current_melody) > 1: #if current melody holds sufficient data to be a melody
    player_intervals = determine_interval(current_melody) #finds the intervals between the players notes
    player_times = determine_times(current_melody)
    similarity = []
    for i, melody in game_melodies.items(): #loops through all melodies in game_melodies
        game_intervals = determine_interval(melody) #finds the intervals between the games notes
        game_times = determine_times(melody) #finds the times for each note
        if len(player_times) >= len(game_times): #if the player has enough times that it could be the melody
            checking_melody = True #initialises checking melody
            playeri = 1
            gamei = 1
            interval_score = 0
            time_score = 0
            while checking_melody == True:
              if playeri - 1 < len(player_times) and gamei - 1 < len(game_times):
                if abs(player_times[-playeri] - game_times[-gamei]) <= 0.3: #if the time difference is small enough, allow it
                  time_score += 1 - abs(player_times[-playeri] - game_times[-gamei])
              else:
                checking_melody = False
              if playeri - 1 < len(player_intervals) and gamei - 1 < len(game_intervals):
                if abs(player_intervals[-playeri] - game_intervals[-gamei]) <= 1: #if the players note is within 1 of where it should be it is allowed
                  interval_score += (2 - abs(player_intervals[-playeri] - game_intervals[-gamei])) / 2
                  gamei += 1
                playeri += 1
              else:
                checking_melody = False
            similarity.append((0.7 * (interval_score / len(game_intervals)) + (0.3 * (time_score / len(game_times))), i))
            print((0.7 * (interval_score / len(game_intervals)) + (0.3 * (time_score / len(game_times))), i))
    highest_similarity, melody_index = max(similarity, key = lambda x: x[0])
    if highest_similarity > 0.4: #if there are enough correct intervals and times
      potential_melody.append(melody_index) #adds the melody ID to potential_melody
  return current_melody, run_check_melody, potential_melody