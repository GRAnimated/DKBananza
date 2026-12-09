import csv
import struct
import ida_bytes
import ida_kernwin
import ida_name
import ida_segment

IDA_NAMES = ['sub_', 'loc_', 'locret_', 'j_', 'nullsub_']

def main():
    output = ida_kernwin.ask_file(True, '*.csv', 'Export entries')

    header = ida_segment.get_segm_by_name('.eh_frame_hdr').start_ea
    frame = ida_segment.get_segm_by_name('.eh_frame').start_ea
    image_base = ida_segment.get_segm_by_name('.text').start_ea
    count = ida_bytes.get_dword(header + 8)
    table = ida_bytes.get_bytes(header + 12, count * 8)
    
    fdes = sorted(header + fde for _, fde in struct.iter_unpack('<ii', table))

    end = fdes[-1] + 4 + ida_bytes.get_dword(fdes[-1])
    data = ida_bytes.get_bytes(frame, end - frame)
    
    with open(output, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(('fde_address', 'address', 'size', 'name'))
        
        for fde in fdes:
            _, _, pc_delta, size = struct.unpack_from('<IIiI', data, fde - frame)
            pc = fde + 8 + pc_delta
            name = ida_name.get_name(pc)
            if name.startswith(tuple(IDA_NAMES)):
                name = ""
            writer.writerow((f'{fde - image_base:08x}', f'{pc - image_base:08x}',
                             f'{size:08x}', name))
    
    print(f'Exported {count} entries to {output}')

if __name__ == '__main__':
    main()
