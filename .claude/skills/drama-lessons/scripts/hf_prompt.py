"""Higgsfield version of a clip prompt: its guide forbids @tags; references are named by attachment order.
usage: hf_prompt.py S18  ->  prompts/S18_hf.txt"""
import re, sys
n = sys.argv[1]
t = open(f'prompts/{n}.txt').read()
t = re.sub(r'@image(\d+)', r'image reference \1', t)
t = re.sub(r'@audio(\d+)', r'audio reference \1', t)
t = re.sub(r'@video(\d+)', r'video reference \1', t)
t = re.sub(r'@image\b', 'image reference', t)
assert '@' not in t, 'a tag is left'
open(f'prompts/{n}_hf.txt', 'w').write(t)
print(len(t), 'chars')
