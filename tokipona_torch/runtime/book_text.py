"""Shared lexical tokenization for book retrieval."""
import re

STOP=set('a an the is are was were be been to of in on at for and or with as it its that this these those '
         'what how why which who when where do does did can could would should according say says me tell '
         'about from by you your i my we our their they them he she his her has have had'.split())


def words(text):
    return [s for s in re.findall(r'[^\W_]+',text.lower()) if len(s)>1 and s not in STOP]
