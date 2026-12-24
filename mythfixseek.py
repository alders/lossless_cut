import json
import subprocess
import sys

def main():
    if len(sys.argv) < 2:
        print("Usage: python mythfixseek.py <filename>")
        sys.exit(1)

    input_file = sys.argv[1]

    # Run mediainfo to extract video properties
    command_properties = [
        'mediainfo', '--Output=JSON', input_file
    ]
    result_properties = subprocess.run(command_properties, capture_output=True, text=True)

    if result_properties.returncode != 0:
        print(f"Error running mediainfo: {result_properties.stderr}")
        sys.exit(1)

    # Parse the output for width, height, duration, and number of frames
    data_properties = json.loads(result_properties.stdout)

    # Extract the first video track
    video_track = next((track for track in data_properties['media']['track'] if track['@type'] == 'Video'), None)

    if video_track is None:
        print("No video track found.")
        exit(1)

    # Get width, height, duration, and number of frames
    width = video_track.get('Width', 'N/A')
    height = video_track.get('Height', 'N/A')
    duration = video_track.get('Duration', 'N/A')  # Duration in seconds
    nb_frames = video_track.get('FrameCount', 'N/A')  # Frame count, if available
    frame_rate = video_track.get('FrameRate', 'N/A')  # Frame rate, if available

    # Convert width and height to integers
    if isinstance(width, str):
        width = int(width)
    if isinstance(height, str):
        height = int(height)

    # Convert duration to milliseconds
    if isinstance(duration, str):
        duration_ms = float(duration) * 1000  # Convert seconds to milliseconds
    else:
        duration_ms = float(duration) * 1000

    if isinstance(frame_rate, str):
        frame_rate = float(frame_rate)

    # Create XML output
    with open('/tmp/seek_table.xml', 'w') as f:
        # Write the XML header and opening tags
        f.write("<?xml version='1.0' encoding='utf-8'?>\n")
        f.write("<metadata>\n")
        f.write("  <item>\n")
        f.write("    <markup>\n")

        # Write video properties as <mark> entries
        f.write(f'      <mark data="{duration_ms:.0f}" type="33" frame="0"/>\n')  # Duration in ms (duplicate for type 33)
        f.write(f'      <mark data="{nb_frames}" type="34" frame="0"/>\n')  # Total number of frames
        f.write(f'      <mark data="{width}" type="30" frame="1"/>\n')  # Width
        f.write(f'      <mark data="{height}" type="31" frame="1"/>\n')  # Height

        # Run ffprobe to extract video packets
        command_packets = [
            'ffprobe',
            '-select_streams',
            'v',
            '-show_packets',
            '-of',
            'json',
            input_file
        ]
        result_packets = subprocess.run(command_packets, capture_output=True, text=True)

        if result_packets.returncode != 0:
            print(f"Error running ffprobe: {result_packets.stderr}")
            sys.exit(1)

        data_packets = json.loads(result_packets.stdout)

        # Write initial seek entries
        f.write('      <seek data="0" type="9" frame="0"/>\n')

        # Process packets to extract I-frames
        startFrame = True
        for packet in data_packets['packets']:
            if 'K' in packet['flags']:  # Check if the packet is an I-frame
                pts_time = float(packet['pts_time'])  # Get pts_time as float
                pos = packet['pos']

                # Calculate the frame number
                frame_number = int(pts_time * frame_rate)
                if startFrame:
                    start_frame_number = frame_number
                    start_pts_time = pts_time
                    startFrame = False
                else:
                    # Write entry for MARK_GOP_BYFRAME with swapped attributes
                    f.write(f'      <seek data="{pos}" type="9" frame="{frame_number - start_frame_number}"/>\n')
                    # Write entry for MARK_DURATION_MS with swapped attributes
                    f.write(f'      <seek data="{(pts_time - start_pts_time) * 1000:.0f}" type="33" frame="{frame_number - start_frame_number}"/>\n')  # Convert duration to milliseconds

        # Close the XML tags
        f.write("    </markup>\n")
        f.write("  </item>\n")
        f.write("</metadata>\n")

if __name__ == "__main__":
    main()
