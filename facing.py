"""World actors look toward a nearby partner; otherwise face into the room."""
def toward(actor_x,target_x,fallback='left'):
 if abs(target_x-actor_x)<16:return fallback
 return 'right' if target_x>actor_x else 'left'

def staff_facing(x,y,player):
 inward=toward(x,640)
 if (x-player.x)**2+(y-player.y)**2<=240**2:
  return toward(x,player.x,inward)
 return inward

def visitor_facing(visitor,player):
 # Walking direction belongs to movement, not to the observer.
 if visitor.state in ('entering','leaving'):return visitor.facing
 if (visitor.x-player.x)**2+(visitor.y-player.y)**2<=200**2:
  return toward(visitor.x,player.x,visitor.facing)
 return visitor.facing
