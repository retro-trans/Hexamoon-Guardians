"""Boot a build with ten chapter saves and stop on the load list (own emulator session only).
py -3.11 tools/jump.py CUE CODE [CODE ...]"""
import sys,subprocess
D=['py','-3.11','E:/Emu/DuckStationAI/duck.py']; CARD='E:/Emu/DuckStationAI/portable/memcards/Hexamoon Guardians (Japan)_1.mcd'
subprocess.run(D+['stop'],capture_output=True)
subprocess.run([sys.executable,'tools/mksave.py',CARD,*sys.argv[2:]],check=True)
subprocess.run(D+['start','--debug',sys.argv[1]],check=True,capture_output=True)
subprocess.run([sys.executable,'tools/shots.py','--save','1','wait:9000 start:150 wait:2500 start:150 wait:2500 start:150 wait:1500 start:150 wait:1500','circle:150 wait:7000'],check=True)
