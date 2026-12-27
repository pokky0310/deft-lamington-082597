extends Control
## Multitouch by finger id, no per-frame allocations in movement state. Landscape HUD.
var game: Node
var move_vector := Vector2.ZERO
var move_id := -1
var look_id := -1
var move_origin := Vector2.ZERO
var move_knob := Vector2.ZERO
var run_id := -1
var fps_text := "--"
var clock := 0.0
var panel_dark: StyleBoxFlat
var button_dark: StyleBoxFlat
var button_on: StyleBoxFlat

func _ready() -> void:
	panel_dark = _panel(Color(.045,.09,.13,.72),12)
	button_dark = _panel(Color(.045,.09,.13,.72),14)
	button_on = _panel(Color(.19,.37,.46,.88),14)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process(true)

func _process(delta: float) -> void:
	clock += delta
	if clock>.35:
		fps_text = str(Engine.get_frames_per_second())
		clock = 0
	queue_redraw()

func _button_rect(name: String) -> Rect2:
	match name:
		"RUN": return Rect2(size.x-222,size.y-174,90,66)
		"JUMP": return Rect2(size.x-116,size.y-174,90,66)
		"CROUCH": return Rect2(size.x-222,size.y-96,90,66)
		"VIEW": return Rect2(size.x-116,size.y-96,90,66)
		"1F": return Rect2(size.x*.5-72,14,64,44)
		"2F": return Rect2(size.x*.5+8,14,64,44)
	return Rect2()

func _draw() -> void:
	if game == null:
		return
	var font := ThemeDB.fallback_font
	var accent := Color(.65,.86,.94,.95)
	var label := "WORLD159  NATIVE N01   |   FPS "+fps_text
	draw_style_box(panel_dark,Rect2(18,14,330,44))
	draw_string(font,Vector2(30,43),label,HORIZONTAL_ALIGNMENT_LEFT,-1,20,Color.WHITE)
	var origin := move_origin if move_id>=0 else Vector2(114,size.y-116)
	draw_circle(origin,65,Color(.08,.14,.19,.35))
	draw_arc(origin,65,0,TAU,60,Color(.9,.94,.98,.6),2,true)
	draw_circle(move_knob if move_id>=0 else origin,25,Color(.8,.92,.97,.62))
	for caption in ["RUN","JUMP","CROUCH","VIEW","1F","2F"]:
		var r := _button_rect(caption)
		var selected: bool = (caption=="RUN" and game.sprint) or (caption=="CROUCH" and game.crouch) or (caption=="VIEW" and game.first_person) or (caption=="1F" and game.active_floor==0) or (caption=="2F" and game.active_floor==1)
		draw_style_box(button_on if selected else button_dark,r)
		var w := font.get_string_size(caption,HORIZONTAL_ALIGNMENT_LEFT,-1,18).x
		draw_string(font, r.position+Vector2((r.size.x-w)/2,r.size.y*.5+6),caption,HORIZONTAL_ALIGNMENT_LEFT,-1,18,Color.WHITE)
	draw_circle(size*.5,2.5,Color.WHITE)
	draw_string(font,Vector2(24,size.y-22),"MOVE  /  drag right to look",HORIZONTAL_ALIGNMENT_LEFT,-1,17,accent)

func _panel(color: Color,radius: int) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color=color
	style.set_corner_radius_all(radius)
	return style

func _input(event: InputEvent) -> void:
	if game==null or not game.ready_game:
		return
	if event is InputEventScreenTouch:
		if event.pressed:
			for caption in ["RUN","JUMP","CROUCH","VIEW","1F","2F"]:
				if _button_rect(caption).has_point(event.position):
					match caption:
						"RUN": game.sprint=true; run_id=event.index
						"JUMP": game.jump_requested=true
						"CROUCH": game.set_crouch(not game.crouch)
						"VIEW": game.toggle_view()
						"1F": game.spawn_floor(0)
						"2F": game.spawn_floor(1)
					get_viewport().set_input_as_handled()
					return
			if event.position.x<size.x*.36 and event.position.y>size.y*.45 and move_id<0:
				move_id=event.index; move_origin=event.position; move_knob=move_origin
			elif event.position.x>=size.x*.36 and look_id<0:
				look_id=event.index
		else:
			if event.index==move_id:
				move_id=-1;move_vector=Vector2.ZERO
			if event.index==look_id:
				look_id=-1
			if event.index==run_id:
				run_id=-1;game.sprint=false
	elif event is InputEventScreenDrag:
		if event.index==move_id:
			var diff: Vector2=event.position-move_origin
			move_vector=(diff/65).limit_length(1)
			move_knob=move_origin+move_vector*65
		elif event.index==look_id:
			game.look_delta(event.relative)
	elif event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and event.pressed:
		# Mouse controls for desktop testing, independent of native touch.
		for caption in ["RUN","JUMP","CROUCH","VIEW","1F","2F"]:
			if _button_rect(caption).has_point(event.position):
				match caption:
					"RUN": game.sprint=not game.sprint
					"JUMP": game.jump_requested=true
					"CROUCH": game.set_crouch(not game.crouch)
					"VIEW": game.toggle_view()
					"1F": game.spawn_floor(0)
					"2F": game.spawn_floor(1)
