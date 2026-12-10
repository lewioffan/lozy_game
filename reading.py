"""Shared typewriter and read-only dialogue history; no gameplay rewinds."""
class Reader:
    def __init__(self):self.reset()
    def reset(self):
        self.key=None;self.lines=[];self.visible=0.;self.idle=0;self.history=[];self.enabled=False;self.pending_visible=None
    def show(self,speaker,lines,key):
        if key!=self.key:
            self.key=key;self.lines=list(lines);self.visible=0.;self.idle=0
            if self.pending_visible is not None:
                self.visible=min(self.total,self.pending_visible);self.pending_visible=None
            entry=(speaker,'\n'.join(lines))
            if not self.history or self.history[-1]!=entry:self.history.append(entry)
            self.history=self.history[-150:]
    @property
    def total(self):return sum(map(len,self.lines))
    @property
    def complete(self):return not self.enabled or self.visible>=self.total
    def update(self,dt,speed):
        if not self.enabled:return
        if speed==0:self.visible=self.total
        else:self.visible=min(self.total,self.visible+dt*speed/1000)
        if self.complete:self.idle+=dt
    def reveal(self):self.visible=self.total;self.idle=0
    def shown_lines(self):
        if not self.enabled:return self.lines
        remaining=int(self.visible);result=[]
        for line in self.lines:
            result.append(line[:max(0,remaining)]);remaining-=len(line)
        return result


READER=Reader()
