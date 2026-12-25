"""Offline evidence assistant + optional prompt export for a human-reviewed LLM workflow."""
from pathlib import Path
import argparse,json
P=Path(__file__).resolve().parent/'outputs'/'verified_answers.json'
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('question',nargs='?',default='What is total net revenue?')
    parser.add_argument('--export-prompt',action='store_true',help='Print an evidence-only prompt for an external LLM; no network call.')
    args=parser.parse_args()
    evidence=json.loads(P.read_text())
    if args.export_prompt:
        print('Use only the facts below. Quote the evidence source for your response. Say insufficient evidence for questions not covered. Do not invent figures. Human verification is required.')
        print(json.dumps(evidence,indent=2));print('Question:',args.question)
    else:
        matches=[x for x in evidence if x['question'].strip().casefold()==args.question.strip().casefold()]
        if matches: print(matches[0]['answer']+'\nSource: '+matches[0]['source'])
        else: print('Insufficient verified evidence. Supported questions:\n'+'\n'.join(x['question'] for x in evidence))
if __name__=='__main__': main()
