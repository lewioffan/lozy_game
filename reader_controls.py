"""Global VN toolbar and paused settings/save/load/history overlays."""
import pygame
from fonts import get_font
from reading import READER
from settings import GAME_SETTINGS,load_preferences,save_preferences
from ui import Button


class ReaderControls:
    def __init__(self,game):
        self.game=game;self.modal=None;self.auto=False;self.notice='';self.history_index=0
        self.pointer=(0,0);self.mouse_down=False
        self.confirm_slot=None;load_preferences();READER.enabled=True

    def target(self):
        scene=self.game.current_scene
        from scenes.prologue import Prologue
        if isinstance(scene,Prologue):return scene
        panel=getattr(scene,'story_panel',None)
        if panel and panel.event:return panel
        dialogue=getattr(scene,'dialogue',None)
        if dialogue and dialogue.visible:return dialogue
        return None

    def open(self,kind):
        self.modal=kind;self.confirm_slot=None;self.notice='';READER.idle=0
        if kind=='history':self.history_index=max(0,len(READER.history)-2)

    def perform(self,slot):
        from manual_saves import write_slot,read_slot,restore
        try:
            if self.modal=='save':
                try:read_slot(slot);exists=True
                except (OSError,ValueError,TypeError):exists=False
                if exists and self.confirm_slot!=slot:
                    self.confirm_slot=slot;self.notice='В слоте уже есть запись. Нажмите его ещё раз для перезаписи.';return
                write_slot(self.game,slot);self.notice=f'Слот {slot} сохранён.';self.confirm_slot=None
            else:
                restore(self.game,read_slot(slot));self.modal=None;self.auto=False
        except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError) as error:
            self.notice='Не удалось сохранить: '+str(error) if self.modal=='save' else 'Слот пуст или повреждён. Текущая игра не изменена.'

    def speed(self,value):
        GAME_SETTINGS['text_speed']=value
        try:save_preferences();self.notice='Настройки сохранены.'
        except OSError:self.notice='Скорость изменена, но записать настройки на диск не удалось.'

    def buttons(self):
        buttons=[]
        def add(rect,text,fn):buttons.append(Button(*rect,text,get_font('ui',15),fn))
        if self.modal:
            add((920,128,100,32),'Закрыть',lambda:setattr(self,'modal',None))
            if self.modal in ('save','load'):
                from manual_saves import read_slot
                for i in range(1,4):
                    try:
                        data=read_slot(i);description=data.get('date','')+' / '+('Вступление' if data['kind']=='prologue' else 'День '+str(data['day']['number']))
                    except (OSError,ValueError,KeyError,TypeError):description='Пустой слот'
                    add((280,212+(i-1)*87,720,66),f'{i}   {description}',lambda i=i:self.perform(i))
            elif self.modal=='settings':
                for i,(label,value) in enumerate((('Медленно',20),('Обычно',40),('Быстро',70),('Сразу',0))):
                    mark='✓ ' if GAME_SETTINGS['text_speed']==value else ''
                    add((280+i*185,238,170,44),mark+label,lambda v=value:self.speed(v))
                add((280,332,340,44),'Автопрокрутка: '+str(GAME_SETTINGS['auto_delay']//1000)+' сек.',self.cycle_delay)
                add((650,332,340,44),'Полный экран / окно',self.game.toggle_fullscreen)
                add((280,390,710,40),'Терпение гостей: '+('включено' if GAME_SETTINGS['patience_enabled'] else 'без ограничения'),self.toggle_patience)
            elif self.modal=='history':
                add((280,516,170,40),'← Раньше',lambda:setattr(self,'history_index',max(0,self.history_index-1)))
                add((820,516,170,40),'Позже →',lambda:setattr(self,'history_index',min(max(0,len(READER.history)-1),self.history_index+1)))
            return buttons
        if self.target():
            entries=[('Сохранить',lambda:self.open('save')),('Загрузить',lambda:self.open('load')),
                     ('Настройки',lambda:self.open('settings')),('Назад',lambda:self.open('history')),
                     ('Авто: вкл' if self.auto else 'Авто',self.toggle_auto)]
            for i,(text,fn) in enumerate(entries):add((52+i*152,666,142,26),text,fn)
        elif self.game.current_scene.__class__.__name__!='MainMenu':
            for i,(text,kind) in enumerate((('Сохранить','save'),('Загрузить','load'),('Настройки','settings'))):
                add((920+i*115,153,108,30),text,lambda k=kind:self.open(k))
        return buttons

    def toggle_patience(self):
        GAME_SETTINGS['patience_enabled']=not GAME_SETTINGS['patience_enabled']
        try:save_preferences()
        except OSError:self.notice='Настройка изменена только на эту сессию.'

    def cycle_delay(self):
        GAME_SETTINGS['auto_delay']=1000+GAME_SETTINGS['auto_delay']%5000
        try:save_preferences()
        except OSError:self.notice='Настройка изменена только на эту сессию.'

    def toggle_auto(self):self.auto=not self.auto;READER.idle=0

    def handle_event(self,event):
        if hasattr(event,'pos'):self.pointer=event.pos
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:self.mouse_down=True
        if event.type==pygame.MOUSEBUTTONUP and event.button==1:self.mouse_down=False
        if getattr(getattr(self.game.current_scene,'fade',None),'active',False):return True
        if event.type==pygame.KEYDOWN and event.key==pygame.K_ESCAPE:
            self.modal=None if self.modal else 'settings';return True
        for button in self.buttons():
            if button.handle_event(event):return True
        if self.modal:return True
        target=self.target()
        if target:
            advance=(event.type==pygame.KEYDOWN and event.key in (pygame.K_RETURN,pygame.K_SPACE,pygame.K_e,pygame.K_1,pygame.K_2))
            click=event.type==pygame.MOUSEBUTTONDOWN and event.button==1
            if (advance or click) and not READER.complete:
                READER.reveal();return True
        return False

    def update(self,dt):
        if self.modal:return
        READER.update(dt,GAME_SETTINGS['text_speed'])
        target=self.target()
        if not self.auto or not target or not READER.complete:return
        if getattr(target,'buttons',[]) and getattr(target,'reply',None) is None:return
        if READER.idle>=GAME_SETTINGS['auto_delay']+min(READER.total*12,2000):
            READER.idle=0;target.advance()

    def draw(self,surface):
        if getattr(getattr(self.game.current_scene,'fade',None),'active',False) and not self.modal:return
        if self.modal:
            from novel_ui import wrap
            veil=pygame.Surface(surface.get_size(),pygame.SRCALPHA);veil.fill((18,12,11,215));surface.blit(veil,(0,0))
            rect=pygame.Rect(245,115,790,480)
            pygame.draw.rect(surface,(42,27,26),rect,border_radius=8)
            pygame.draw.rect(surface,(165,148,108),rect,1,border_radius=8)
            titles={'save':'Сохранение','load':'Загрузка','settings':'Настройки','history':'Прочитанные реплики'}
            surface.blit(get_font('ui',26).render(titles[self.modal],True,(238,219,180)),(280,143))
            if self.modal=='settings':
                surface.blit(get_font('ui',19).render('Скорость появления текста',True,(221,226,212)),(280,198))
                surface.blit(get_font('ui',16).render('Нажатие во время печати сначала раскрывает реплику целиком.',True,(192,204,194)),(280,450))
                surface.blit(get_font('ui',16).render('Авторежим никогда не выбирает ответ за вас.',True,(192,204,194)),(280,478))
            if self.modal=='history' and READER.history:
                name,text=READER.history[self.history_index]
                surface.blit(get_font('ui',19).render(name,True,(238,219,180)),(280,198))
                for i,line in enumerate(wrap(text,get_font('ui',18),710)[:11]):
                    surface.blit(get_font('ui',18).render(line,True,(221,226,212)),(280,232+i*23))
            if self.notice:
                for i,line in enumerate(wrap(self.notice,get_font('ui',15),715)[:2]):surface.blit(get_font('ui',15).render(line,True,(236,208,153)),(280,(545 if self.modal=='settings' else 462)+i*20))
        for button in self.buttons():
            button.hovered=button.rect.collidepoint(self.pointer)
            button.pressed=button.hovered and self.mouse_down
            button.draw(surface)
