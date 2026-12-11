from pathlib import Path
import xml.etree.ElementTree as ET
from textwrap import dedent

package_dir = Path(r"/home/ryan/workspace/ros-projects/ros2-workspace/ros2_tutorial_workspace/src/cpp_package_with_interfaces")
ros2_dependencies = [
    "geometry_msgs"
]

package_xml = package_dir / "package.xml"
cmake_file = package_dir / "CMakeLists.txt"

msg_dir = package_dir / "msg"
srv_dir = package_dir / "srv"
action_dir = package_dir / "action"

for p in (msg_dir, srv_dir, action_dir):
    p.mkdir(exist_ok=True)

# =====================================================================
# Update package.xml file
# =====================================================================
def create_node(tag, text, tail):
    node = ET.Element(tag)
    node.text = text
    node.tail = tail
    return node

def get_package_tage_line_index(lines):
    for index, line in enumerate(lines):
        if line.startswith('<package format='):
            return index
    return -1


def update_package_xml_file(package_xml, ros2_dependencies):
    package_xml_lines = package_xml.read_text().splitlines()

    tree = ET.parse(package_xml)
    root = tree.getroot()
    ament_cmake = [x for x in root.findall("buildtool_depend") if x.text == "ament_cmake"]
    assert len(ament_cmake) == 1
    ament_cmake = ament_cmake[0]
    index = list(root).index(ament_cmake)
    prev_tail = list(root)[index-1].tail

    if prev_tail.startswith("\n\n"):
        prev_tail = prev_tail[1:]

    nodes = [create_node("depend", dep, prev_tail) for dep in ros2_dependencies]
    nodes[-1].tail = "\n" + nodes[-1].tail

    nodes.extend([
        create_node("buildtool_depend", "rosidl_default_generators", prev_tail),
        create_node("exec_depend", "rosidl_default_runtime", prev_tail),
        create_node("member_of_group", "rosidl_interface_packages", prev_tail)
    ])
    nodes[-1].tail = "\n" + nodes[-1].tail


    for offset, node in enumerate(nodes, start=1):
        root.insert(index + offset, node)

    xml_str = ET.tostring(root, encoding="unicode", xml_declaration=True)
    new_lines = xml_str.split('\n')
    start_line_index = get_package_tage_line_index(new_lines)
    package_line_index = get_package_tage_line_index(package_xml_lines)
    result = package_xml_lines[:package_line_index] + new_lines[start_line_index:]

    with open(package_xml, 'w') as f:
        for line in result:
            f.write(line)
            f.write("\n")

    return "\n".join(result)

print(update_package_xml_file(package_xml, ros2_dependencies))

# =====================================================================
# Update CMakeLists.txt file
# =====================================================================
def get_find_ament_cmake_line_index(lines):
    for i, line in enumerate(lines):
        if line.strip() == 'find_package(ament_cmake REQUIRED)':
            return i
    return -1

def update_cmake_file(cmake_file, ros2_dependencies):
    TEMPLATE = dedent("""
    # <start>ROS2 Interface Directives</start>
    find_package(rosidl_default_generators REQUIRED)
    
    set(interface_files
        # TODO: Add interface data structure type file
    )
    
    rosidl_generate_interfaces(${PROJECT_NAME}
      ${interface_files}
      DEPENDENCIES
      [=[ros2_dependencies]=]
    )
    
    ament_export_dependencies(
      rosidl_default_runtime
    )
    # <end>ROS2 Interface Directives</end>
    """)

    # find_package(ament_cmake REQUIRED)
    cmake_file_lines = cmake_file.read_text().splitlines()
    target_index = get_find_ament_cmake_line_index(cmake_file_lines)
    assert target_index != -1
    x = cmake_file_lines[:(target_index+1)]
    z = cmake_file_lines[target_index+1:]
    ros2_dependencies_str = "\n  ".join(ros2_dependencies)
    y1 = [f"find_package({dep} REQUIRED)"  for dep in ros2_dependencies]
    y2 = TEMPLATE.replace("[=[ros2_dependencies]=]", ros2_dependencies_str).split("\n")
    result = x + y1 + y2 + z
    with open(cmake_file, 'w') as f:
        for line in result:
            f.write(line)
            f.write("\n")

    return "\n".join(result)

print(update_cmake_file(cmake_file, ros2_dependencies))

