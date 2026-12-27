extends Node3D
## N01 native pilot. Stage207 geometry is imported from a verified source; collision proxies
## are independent. The original playable avatar, transitions, cars and the world remain later work.
const WALK_SPEED := 3.0
const RUN_SPEED := 5.0
const CROUCH_SPEED := 1.4
const GRAVITY := 19.0
const SPAWNS := [Vector3(6.4, 0.16, -2.4), Vector3(17.35, 4.12, -7.3)]
const HUD = preload("res://scripts/touch_hud.gd")
var player: CharacterBody3D
var capsule: CapsuleShape3D
var body_shape: CollisionShape3D
var avatar: MeshInstance3D
var camera: Camera3D
var house: Node3D
var hud: Control
var yaw := 0.0
var pitch := -0.04
var first_person := false
var sprint := false
var crouch := false
var jump_requested := false
var active_floor := 0
var ready_game := false
var follow_dist := 3.0
var avatar_height := 1.65
var qa_move := Vector2.ZERO
var qa_mode := false
var source_report: Dictionary = {}
var collision_nodes := 0
var boot_time_ms := 0

func _ready() -> void:
	boot_time_ms = Time.get_ticks_msec()
	qa_mode = "--qa" in OS.get_cmdline_user_args()
	Engine.max_fps = 60
	_make_environment()
	var model: PackedScene = load("res://assets/house_batched.glb")
	assert(model != null, "Verified house model missing; run tools/prepare_house.py")
	house = model.instantiate()
	add_child(house)
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://assets/inventory.json"))
	if parsed is Dictionary:
		source_report = parsed
	_make_collision()
	_make_player()
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = HUD.new()
	layer.add_child(hud)
	hud.game = self
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	spawn_floor(0)
	ready_game = true
	print("N01_READY ", JSON.stringify({"batches": source_report.get("render_batches", 0),"collision_nodes": collision_nodes,"load_ms": Time.get_ticks_msec()-boot_time_ms,"headless": DisplayServer.get_name()=="headless"}))
	if qa_mode:
		call_deferred("_run_qa")

func _make_environment() -> void:
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("9bbbd0")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(1.0, 1.0, 1.0)
	env.ambient_light_energy = 0.85
	world.environment = env
	add_child(world)

func _read_faces(path: String) -> PackedVector3Array:
	var bytes := FileAccess.get_file_as_bytes(path)
	assert(bytes.size() > 0 and bytes.size() % 36 == 0)
	var f := bytes.to_float32_array()
	var result := PackedVector3Array()
	result.resize(f.size()/3)
	for i in result.size():
		result[i] = Vector3(f[3*i], f[3*i+1], f[3*i+2])
	return result

func _make_collision() -> void:
	for filename in ["walk_faces.bin", "wall_faces.bin"]:
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(_read_faces("res://assets/"+filename))
		var static_body := StaticBody3D.new()
		static_body.name = filename.get_basename()
		static_body.collision_layer = 1
		static_body.collision_mask = 0
		var node := CollisionShape3D.new()
		node.shape = shape
		static_body.add_child(node)
		add_child(static_body)
		collision_nodes += 1
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://assets/collision_boxes.json"))
	assert(parsed is Array)
	var static_body := StaticBody3D.new()
	static_body.name = "FurnitureProxies"
	static_body.collision_layer = 1
	static_body.collision_mask = 0
	add_child(static_body)
	for item in parsed:
		var lo := Vector3(item.min[0],item.min[1],item.min[2])
		var hi := Vector3(item.max[0],item.max[1],item.max[2])
		var size_v := hi-lo
		if size_v.length() < 0.01:
			continue
		var box := BoxShape3D.new()
		box.size = Vector3(maxf(size_v.x,.025),maxf(size_v.y,.025),maxf(size_v.z,.025))
		var shape_node := CollisionShape3D.new()
		shape_node.shape = box
		shape_node.position = (hi+lo)*.5
		static_body.add_child(shape_node)
		collision_nodes += 1

func _make_player() -> void:
	player = CharacterBody3D.new()
	player.name = "Player"
	player.collision_layer = 2
	player.collision_mask = 1
	player.floor_snap_length = .25
	player.floor_max_angle = deg_to_rad(52)
	player.safe_margin = .015
	add_child(player)
	capsule = CapsuleShape3D.new()
	capsule.radius = .20
	capsule.height = avatar_height
	body_shape = CollisionShape3D.new()
	body_shape.shape = capsule
	body_shape.position.y = avatar_height*.5
	player.add_child(body_shape)
	# Clearly temporary native controller avatar; not the original character model.
	avatar = MeshInstance3D.new()
	var mesh := CapsuleMesh.new()
	mesh.radius = .23
	mesh.height = 1.65
	avatar.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color("283e50")
	avatar.material_override = mat
	avatar.position.y = .825
	player.add_child(avatar)
	camera = Camera3D.new()
	camera.fov = 69.0
	camera.near = .07
	camera.far = 160.0
	add_child(camera)
	camera.current = true

func spawn_floor(index: int) -> void:
	active_floor = clampi(index,0,1)
	player.position = SPAWNS[active_floor]
	player.velocity = Vector3.ZERO
	yaw = 0.0 if active_floor==0 else -PI*.5
	pitch = -0.05
	_update_camera()

func look_delta(delta: Vector2) -> void:
	# Rightward finger -> turn right; vertical direction follows user-requested inversion.
	yaw -= delta.x*.004
	pitch = clampf(pitch + delta.y*.003, -1.15, 1.05)

func toggle_view() -> void:
	first_person = not first_person
	avatar.visible = not first_person
	_update_camera()

func set_crouch(on: bool) -> void:
	if crouch==on:
		return
	if not on:
		# Standing requires a clear capsule; avoid clipping the head into geometry.
		var stand := CapsuleShape3D.new()
		stand.radius = .20
		stand.height = 1.65
		var query := PhysicsShapeQueryParameters3D.new()
		query.shape = stand
		query.transform = Transform3D(Basis.IDENTITY,player.position+Vector3.UP*.85)
		query.collision_mask = 1
		if not get_world_3d().direct_space_state.intersect_shape(query,1).is_empty():
			return
	crouch = on
	avatar_height = 1.02 if on else 1.65
	capsule.height = avatar_height
	body_shape.position.y = avatar_height*.5
	avatar.scale.y = avatar_height/1.65
	avatar.position.y = avatar_height*.5

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_SPACE: jump_requested = true
			KEY_V: toggle_view()
			KEY_1: spawn_floor(0)
			KEY_2: spawn_floor(1)
			KEY_C: set_crouch(not crouch)
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		look_delta(event.relative)

func _physics_process(delta: float) -> void:
	if not ready_game:
		return
	var move := Vector2(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
	if qa_mode:
		move = qa_move
	elif hud != null and hud.move_vector.length() > .04:
		move = hud.move_vector
	if move.length()>1.0:
		move = move.normalized()
	var rotation_basis := Basis(Vector3.UP,yaw)
	var direction := rotation_basis*Vector3(move.x,0,move.y)
	var speed := CROUCH_SPEED if crouch else (RUN_SPEED if (sprint or Input.is_physical_key_pressed(KEY_SHIFT)) else WALK_SPEED)
	player.velocity.x = direction.x*speed
	player.velocity.z = direction.z*speed
	if not player.is_on_floor():
		player.velocity.y -= GRAVITY*delta
	if jump_requested and player.is_on_floor():
		player.velocity.y = 5.0
	jump_requested = false
	player.move_and_slide()
	if player.position.y < -12.0:
		spawn_floor(active_floor)
	_update_camera()

func _update_camera() -> void:
	if camera == null or player == null:
		return
	var basis := Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,pitch)
	var pivot := player.position + Vector3.UP*(avatar_height-.10)
	var wanted := pivot + basis.z*follow_dist if not first_person else pivot
	if not first_person and ready_game:
		var q := PhysicsRayQueryParameters3D.create(pivot,wanted,1,[player.get_rid()])
		var hit := get_world_3d().direct_space_state.intersect_ray(q)
		if not hit.is_empty():
			wanted = hit.position + (pivot-hit.position).normalized()*.10
	camera.global_position = wanted
	camera.global_basis = basis

func _wait_frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func _capture(name: String) -> void:
	if DisplayServer.get_name()=="headless":
		return
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	assert(image != null and image.get_width()>0)
	var path := "res://qa/"+name+".png"
	assert(image.save_png(ProjectSettings.globalize_path(path))==OK)
	print("N01_CAPTURE ",path," ",image.get_size())

func _run_qa() -> void:
	var results: Array = []
	var samples: Array = []
	for floor_id in [0,1]:
		spawn_floor(floor_id)
		await _wait_frames(24)
		var start := player.position
		var grounded := player.is_on_floor()
		qa_move = Vector2(0,-1)
		await _wait_frames(38)
		qa_move = Vector2.ZERO
		await _wait_frames(10)
		var finish := player.position
		var moved := Vector2(finish.x-start.x,finish.z-start.z).length()
		var floor_y := 0.0 if floor_id==0 else 4.0
		var pass_walk := grounded and player.is_on_floor() and moved>.6 and absf(start.y-floor_y)<.20 and absf(finish.y-floor_y)<.20
		var row := {"floor":floor_id+1,"start":[start.x,start.y,start.z],"end":[finish.x,finish.y,finish.z],"moved_m":moved,"grounded":grounded,"pass":pass_walk}
		results.append(row)
		print("N01_WALK ",JSON.stringify(row))
		if DisplayServer.get_name()!="headless":
			var gaps: Array[float] = []
			var last := Time.get_ticks_usec()
			for frame in 14:
				await RenderingServer.frame_post_draw
				var now := Time.get_ticks_usec()
				if frame>1:
					gaps.append((now-last)/1000.0)
				last = now
			var total := 0.0
			for gap in gaps: total+=gap
			gaps.sort()
			var stat := {"floor":floor_id+1,"fps":1000.0*gaps.size()/total,"p95_ms":gaps[ceili(gaps.size()*.95)-1],"draw_calls":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),"primitives":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)}
			samples.append(stat)
			print("N01_RENDER ",JSON.stringify(stat))
		await _capture("floor_%d_third_person" % (floor_id+1))
		toggle_view()
		await _wait_frames(5)
		await _capture("floor_%d_first_person" % (floor_id+1))
		toggle_view()
	# Motion and touch tests after the two deterministic walk routes.
	spawn_floor(0)
	await _wait_frames(18)
	var grounded_y := player.position.y
	jump_requested=true
	var peak := grounded_y
	for tick in 42:
		await get_tree().physics_frame
		peak=maxf(peak,player.position.y)
	await _wait_frames(20)
	var jump_pass := peak-grounded_y>.25 and player.is_on_floor()
	set_crouch(true)
	var crouch_down := crouch and capsule.height<1.1
	set_crouch(false)
	var crouch_pass := crouch_down and not crouch and capsule.height>1.6
	var wall_pass := false
	for direction in [Vector3.RIGHT,Vector3.LEFT,Vector3.FORWARD,Vector3.BACK]:
		var ray_start := player.position+Vector3.UP*.9
		var query := PhysicsRayQueryParameters3D.create(ray_start,ray_start+direction*10,1,[player.get_rid()])
		var hit := get_world_3d().direct_space_state.intersect_ray(query)
		if not hit.is_empty() and player.test_move(player.global_transform,direction*10):
			wall_pass=true
			break
	var old_yaw := yaw
	var old_pitch := pitch
	look_delta(Vector2(40,-30))
	var look_pass := yaw<old_yaw and pitch<old_pitch
	var touch := InputEventScreenTouch.new()
	touch.index=8; touch.pressed=true; touch.position=Vector2(100,hud.size.y-100)
	hud._input(touch)
	var drag := InputEventScreenDrag.new()
	drag.index=8; drag.position=touch.position+Vector2(0,-48); drag.relative=Vector2(0,-48)
	hud._input(drag)
	var touch_move: bool = hud.move_vector.y<-.5
	touch.pressed=false; hud._input(touch)
	var touch_pass: bool = touch_move and hud.move_vector==Vector2.ZERO
	var extras := {"jump":jump_pass,"jump_height_m":peak-grounded_y,"crouch":crouch_pass,"wall_collision":wall_pass,"inverted_look":look_pass,"touch_joystick":touch_pass}
	var report := {"walk":results,"checks":extras,"render_samples":samples,"renderer":DisplayServer.get_name(),"source":source_report,"verified_mobile_device":false,"physics_only":DisplayServer.get_name()=="headless"}
	var f := FileAccess.open("res://qa/report.json",FileAccess.WRITE)
	f.store_string(JSON.stringify(report,"  "))
	var passed: bool = look_pass and results[0].pass and results[1].pass and jump_pass and crouch_pass and wall_pass and touch_pass
	print("N01_QA ",JSON.stringify(report))
	get_tree().quit(0 if passed else 2)
