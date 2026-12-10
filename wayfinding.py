"""Collision-aware click walking on the same foot plane as WASD."""
import heapq
import math
import pygame


def clear(point,obstacles):
    x,y=point
    return 25<=x<=1250 and 280<=y<=630 and not any(
        pygame.Rect(round(x-12),round(y+12),24,16).colliderect(r) for r in obstacles)


def visible(a,b,obstacles):
    distance=pygame.Vector2(a).distance_to(b)
    steps=max(1,math.ceil(distance/6))
    return all(clear(pygame.Vector2(a).lerp(b,i/steps),obstacles) for i in range(steps+1))


def find_path(start,goal,obstacles):
    nodes=[(x,y) for x in range(30,1251,20) for y in range(280,631,20) if clear((x,y),obstacles)]
    if not nodes:return []
    legal=set(nodes)
    # Local projection handles clicks on furniture, not teleporting through walls.
    source=min(nodes,key=lambda p:pygame.Vector2(p).distance_squared_to(start))
    candidates=sorted(nodes,key=lambda p:pygame.Vector2(p).distance_squared_to(goal))
    target=candidates[0]
    frontier=[(0,source)];cost={source:0};previous={source:None}
    while frontier:
        _,node=heapq.heappop(frontier)
        if node==target:break
        x,y=node
        for neighbor in ((x+20,y),(x-20,y),(x,y+20),(x,y-20)):
            if neighbor not in legal:continue
            score=cost[node]+20
            if score<cost.get(neighbor,float('inf')):
                cost[neighbor]=score;previous[neighbor]=node
                heapq.heappush(frontier,(score+abs(neighbor[0]-target[0])+abs(neighbor[1]-target[1]),neighbor))
    if target not in previous:return []
    path=[];node=target
    while node is not None:path.append(node);node=previous[node]
    path.reverse()
    if not visible(start,source,obstacles):return []
    # String-pull the grid route into natural long segments around furniture.
    result=[];anchor=start;i=0
    while i<len(path):
        j=i
        while j+1<len(path) and visible(anchor,path[j+1],obstacles):j+=1
        result.append(path[j]);anchor=path[j];i=j+1
    if clear(goal,obstacles) and visible(result[-1],goal,obstacles):result.append(tuple(goal))
    return result
