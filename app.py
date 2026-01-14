from flask import Flask, session, redirect, url_for, request
from flask import render_template
from gothonweb import planisphere
from gothonweb import battle

app = Flask(__name__)

@app.route('/')
def index():
    # setup session with starting values; support simple map selection via query param
    map_name = request.args.get('map', 'default')
    session['map_name'] = map_name
    session['room_name'] = planisphere.get_start(map_name)
    return render_template('intro.html')

@app.route('/game', methods=["GET", "POST"])
def game():
    room_name = session.get('room_name')
    map_name = session.get('map_name', 'default')

    if request.method == 'GET':
        if room_name:
            room = planisphere.load_room(room_name, map_name)
            if not room:
                return redirect(url_for('index'))
            return render_template('show_room.html', room=room, choices=room.available_actions())
        return redirect(url_for('index'))

    else:
        action = request.form.get('action')

        if room_name and action:
            # intercept fight trigger
            if action.strip().lower() == 'fight':
                session['battle_state'] = battle.init_state()
                session['battle_log'] = 'Battle begins. The chamber echoes with the Gothon\'s growl.'
                return redirect(url_for('battle_view'))

            room = planisphere.load_room(room_name, map_name)
            next_room = room.go(action) if room else None

            if not next_room:
                session['room_name'] = planisphere.name_room(room, map_name)
            else:
                session['room_name'] = planisphere.name_room(next_room, map_name)

        return redirect(url_for('game'))


@app.route('/battle', methods=["GET", "POST"])
def battle_view():
    state = session.get('battle_state')
    if not state:
        state = battle.init_state()
    log_text = session.pop('battle_log', "Battle begins. The chamber echoes with the Gothon's growl.")

    if request.method == 'POST':
        action = request.form.get('action', '').strip().lower()
        state, log_text, outcome = battle.take_turn(state, action)
        session['battle_state'] = state
        session['battle_log'] = log_text

        if outcome == 'victory':
            session.pop('battle_state', None)
            session['room_name'] = planisphere.name_room(planisphere.laser_weapon_armory)
            session['battle_log'] = log_text + " Your blade pierces the red core—time slows, then a bloom of light drives the monster down."
            session['battle_result'] = 'victory'
            return redirect(url_for('battle_view'))

        if outcome == 'defeat':
            session.pop('battle_state', None)
            session['room_name'] = planisphere.name_room(planisphere.death_shot)
            session['battle_log'] = log_text + " The Gothon crashes through your guard; darkness folds over your sight." 
            session['battle_result'] = 'defeat'
            return redirect(url_for('battle_view'))

        return redirect(url_for('battle_view'))

    result_flag = session.pop('battle_result', None)
    return render_template(
        'battle.html',
        state=state,
        log_text=log_text,
        result=result_flag,
        danger=state['user_hp'] <= battle.DANGER_THRESHOLD,
        max_hp=battle.USER_MAX_HP,
        max_stamina=battle.USER_MAX_STAMINA,
        max_heals=battle.MAX_HEALS,
        gothon_max=battle.GOTHON_MAX_HP,
    )

# YOU SHOULD CHANGE THIS IF YOU PUT ON THE INTERNET
app.secret_key = 'A0Zr98j/3yX R~XHH!jmN]LWX/,?RT'

if __name__ == "__main__":
    app.run()