import unittest
from shellgame.takeover import Arena, Input, Shot
from shellgame.takeover_progress import Undo

class EnvironmentArrowTests(unittest.TestCase):
    def test_four_edges_warn_then_launch_independently_of_relays(self):
        w=Arena(stage=7);w.relay_on.update((0,1))
        for side in range(4):
            w.arrow_timer=.91;w.edge_arrows(.02)
            start,target=w.arrow_warning
            self.assertEqual(target,w.pos)
            self.assertEqual(start[0 if side%2==0 else 1],(60,634,1040,160)[side])
            w.x+=10;w.edge_arrows(.9)
            self.assertIsNone(w.arrow_warning)
            s=w.shots[-1];self.assertEqual(s.owner,'edge_arrow')
            self.assertEqual((s.x,s.y),start)
            self.assertEqual(w.arrow_side,side+1)

    def test_first_stage_is_safe_and_all_later_rooms_have_arrows(self):
        w=Arena(stage=0);w.edge_arrows(10)
        self.assertFalse(w.shots);self.assertIsNone(w.arrow_warning)
        intervals=[]
        for stage in range(1,8):
            w=Arena(stage=stage);interval=w.level.arrow_interval
            intervals.append(interval);w.edge_arrows(interval-.5)
            self.assertIsNotNone(w.arrow_warning);self.assertFalse(w.shots)
            w.edge_arrows(.6);self.assertEqual(w.shots[-1].owner,'edge_arrow')
            self.assertEqual(w.arrow_timer,interval)
        self.assertEqual(intervals,sorted(intervals,reverse=True))

    def test_spider_can_place_web_in_normal_room(self):
        w=Arena(stage=5);m=w.machines['spider']
        w.perform_ability(m,Input(aim=(470,330)))
        self.assertIsNotNone(w.web_screen)

    def test_cover_does_not_stop_environment_arrow(self):
        w=Arena(stage=1)
        w.shots=[Shot(490,200,310,0,'enemy','edge_arrow')]
        w._projectiles(.001);self.assertEqual(len(w.shots),1)

    def test_magnet_cannot_reflect_environment_arrow(self):
        w=Arena(stage=7);m=w.machines['mag']
        s=Shot(m.x+80,m.y,-310,0,'enemy','edge_arrow');w.shots=[s]
        w.magnetic_field(m,w.boss.pos,True)
        self.assertEqual(s.team,'enemy');self.assertEqual(s.vx,-310)
        self.assertEqual(s.owner,'edge_arrow');self.assertEqual(w.boss.exposed,0)

    def test_web_holds_drone_until_screen_expires(self):
        w=Arena(stage=3);d=w.drones[0];w.drones=[d]
        d.x,d.y=740,390;d.anchor=(820,390);w.web_screen=[740,390,.6]
        w.update(.4);self.assertAlmostEqual(d.x,740);self.assertGreater(d.stun,0)
        w.update(.5);self.assertIsNone(w.web_screen);self.assertGreater(d.x,740)

    def test_webbed_drone_still_deals_contact_damage(self):
        w=Arena(stage=3);d=w.drones[0];d.x,d.y=w.pos
        w.web_screen=[w.x,w.y,2.5];hp=w.hp
        w.update(.01);self.assertEqual(w.hp,hp-1);self.assertGreater(d.stun,0)

    def test_web_does_not_make_player_immune_to_own_blast(self):
        from shellgame.takeover_entities import Bomb
        w=Arena(stage=3);w.web_screen=[w.x,w.y,2.5];hp=w.hp
        w.detonate(Bomb(*w.pos));self.assertEqual(w.hp,hp-1)

    def test_ordinary_bullets_still_stop_at_cover(self):
        w=Arena(stage=1);w.shots=[Shot(490,200,310,0,'enemy','drone')]
        w._projectiles(.001);self.assertFalse(w.shots)

    def test_out_of_range_arrow_cannot_be_reflected(self):
        w=Arena(stage=7);m=w.machines['mag']
        s=Shot(m.x+200,m.y,-310,0,'enemy','edge_arrow');w.shots=[s]
        w.magnetic_field(m,w.boss.pos,True);self.assertEqual(s.team,'enemy')

    def test_web_screen_intercepts_arrow_and_expires(self):
        w=Arena(stage=7);w.board(w.machines['spider']);m=w.machines['spider']
        w.perform_ability(m,Input(aim=(420,450)));self.assertIsNotNone(w.web_screen)
        w.shots=[Shot(420,450,310,0,'enemy','edge_arrow')]
        w._projectiles(.01);self.assertFalse(w.shots)
        w.web_screen[2]=.001;w.campaign_step(.01,Input());self.assertIsNone(w.web_screen)

    def test_spider_delays_boss_but_does_not_delay_environment(self):
        w=Arena(stage=7);m=w.machines['spider'];m.x,m.y=650,500
        w.boss.cooldown=.2;before=w.arrow_timer
        w.perform_ability(m,Input(aim=w.boss.pos))
        self.assertGreaterEqual(w.boss.cooldown,3);self.assertEqual(w.arrow_timer,before)

    def test_arrow_hurts_core_but_passes_empty_body(self):
        w=Arena(stage=7);hp=w.hp
        w.shots=[Shot(w.x,w.y,310,0,'enemy','edge_arrow')]
        w._projectiles(.001);self.assertEqual(w.hp,hp-1)
        m=w.machines['ram'];hp=w.hp
        w.shots=[Shot(m.x,m.y,310,0,'enemy','edge_arrow')]
        w._projectiles(.001);self.assertEqual(len(w.shots),1);self.assertEqual(w.hp,hp)

    def test_undo_restores_warning_and_web_state(self):
        w=Arena(stage=7);w.arrow_timer=.5;w.edge_arrows(.01)
        w.web_screen=[420,450,2.5];u=Undo();u.take(w)
        w.edge_arrows(.6);w.web_screen=None
        restored=u.restore();self.assertIsNotNone(restored.arrow_warning)
        self.assertEqual(restored.web_screen,[420,450,2.5]);self.assertFalse(restored.shots)

    def test_arrows_stop_after_boss_is_defeated(self):
        w=Arena(stage=7);w.arrow_timer=.5;w.edge_arrows(.01)
        w.boss.hp=0;w.edge_arrows(5)
        self.assertIsNone(w.arrow_warning);self.assertFalse(w.shots)

if __name__=='__main__':unittest.main()
