import * as exposes from 'zigbee-herdsman-converters/lib/exposes';
import * as m from 'zigbee-herdsman-converters/lib/modernExtend';
import * as reporting from 'zigbee-herdsman-converters/lib/reporting';
import {Zcl} from 'zigbee-herdsman';

const e = exposes.presets;
const ea = exposes.access;

const CLUSTER_NAME = 'manuSpecificZBee213Panel';
const CLUSTER_ID = 0xfc00;
const IMG_MAX_BYTES = 12032;
const IMG_CHUNK_BYTES = 44;
const RAW_IMAGE_BYTES = 250 * 32; // 250 scanlines x 32 bytes (128px @ 2bpp)

const ACCENTS = ['normal', 'yellow', 'red'];
const LED_COLORS = ['off', 'red', 'green', 'blue', 'yellow'];
const LAYOUTS = ['classic', 'sensor', 'alert', 'qr', 'chart', 'custom', 'dashboard'];
const ROTATIONS = ['0', '90', '180', '270'];
const PANEL_STATUSES = ['ok', 'refreshing', 'low_battery_skip', 'busy_timeout', 'qr_error', 'img_error'];

const ICONS = [
    'none', 'thermometer', 'humidity', 'door_open', 'door_closed',
    'window_open', 'lock', 'unlock', 'sun', 'cloud',
    'rain', 'snow', 'trash', 'washer', 'water_drop',
    'flame', 'wifi', 'battery_low', 'alert', 'check',
    'cross', 'bell', 'lightbulb', 'plug', 'home',
    'battery_full', 'motion', 'garage', 'fan', 'air',
    'moon', 'mail', 'energy',
];

const CRC32_TABLE = (() => {
    const t = new Uint32Array(256);
    for (let i = 0; i < 256; i++) {
        let c = i;
        for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
        t[i] = c >>> 0;
    }
    return t;
})();

function crc32(buf) {
    let c = 0xffffffff;
    for (let i = 0; i < buf.length; i++) {
        c = CRC32_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
    }
    return (c ^ 0xffffffff) >>> 0;
}

function xorLines32(raw) {
    const out = Buffer.alloc(raw.length);
    const prev = Buffer.alloc(32);
    for (let y = 0; y < 250; y++) {
        const base = y * 32;
        for (let i = 0; i < 32; i++) {
            const v = raw[base + i];
            out[base + i] = v ^ prev[i];
            prev[i] = v;
        }
    }
    return out;
}

function lzCompress2048(src) {
    const n = src.length;
    const head = new Int32Array(4096).fill(-1);
    const out = [];
    let anchor = 0;
    let pos = 0;

    const pushLen = (v) => {
        while (v >= 255) {
            out.push(255);
            v -= 255;
        }
        out.push(v);
    };

    while (pos + 4 <= n) {
        const key = (src[pos] | (src[pos + 1] << 8) | (src[pos + 2] << 16) | (src[pos + 3] << 24)) >>> 0;
        const h = ((Math.imul(key, 2654435761) >>> 20) & 0xfff);
        const m = head[h];
        head[h] = pos;
        if (m >= 0 && pos - m >= 1 && pos - m <= 2048 &&
            src[m] === src[pos] && src[m + 1] === src[pos + 1] &&
            src[m + 2] === src[pos + 2] && src[m + 3] === src[pos + 3]) {
            let ml = 4;
            while (pos + ml < n && src[m + ml] === src[pos + ml]) ml++;
            const lit = pos - anchor;
            const mlc = ml - 4;
            out.push(((lit >= 15 ? 15 : lit) << 4) | (mlc >= 15 ? 15 : mlc));
            if (lit >= 15) pushLen(lit - 15);
            for (let i = anchor; i < pos; i++) out.push(src[i]);
            const off = pos - m;
            out.push(off & 0xff, (off >> 8) & 0xff);
            if (mlc >= 15) pushLen(mlc - 15);
            for (let i = pos + 1; i < Math.min(pos + ml, n - 3); i++) {
                const k2 = (src[i] | (src[i + 1] << 8) | (src[i + 2] << 16) | (src[i + 3] << 24)) >>> 0;
                head[(Math.imul(k2, 2654435761) >>> 20) & 0xfff] = i;
            }
            pos += ml;
            anchor = pos;
            continue;
        }
        pos++;
    }
    const rem = n - anchor;
    if (rem > 0) {
        out.push((rem >= 15 ? 15 : rem) << 4);
        if (rem >= 15) pushLen(rem - 15);
        for (let i = anchor; i < n; i++) out.push(src[i]);
    }
    return Buffer.from(out);
}

function resolveIconId(val) {
    if (typeof val === 'number') return Number.isInteger(val) ? val : -1;
    const clean = String(val).trim().toLowerCase().replace(/^mdi:/, '').replace(/-/g, '_');
    return ICONS.indexOf(clean);
}

function encodeInlineIcon(text) {
    const s = String(text ?? '');
    const match = s.match(/^\[([a-z0-9_:-]+)\]\s*(.*)$/i);
    if (match) {
        const id = resolveIconId(match[1]);
        if (id >= 1 && id <= 32) {
            return String.fromCharCode(0x1c, 0x40 + id) + match[2];
        }
    }
    return s;
}

function decodeInlineIcon(text) {
    if (typeof text !== 'string') return text;
    if (text.length >= 2 && text.charCodeAt(0) === 0x1c) {
        const id = text.charCodeAt(1) - 0x40;
        if (id >= 1 && id < ICONS.length) {
            return `[${ICONS[id]}] ` + text.slice(2);
        }
    }
    return text;
}

function encodeChartArray(arr) {
    const nums = arr.slice(0, 44).map(Number).filter((v) => Number.isFinite(v));
    if (nums.length === 0) return '';
    const min = Math.min(...nums);
    const max = Math.max(...nums);
    const autoScale = min < 0 || max > 100;
    return nums.map((v) => {
        let scaled;
        if (!autoScale) {
            scaled = Math.round((v / 100) * 92);
        } else if (max === min) {
            scaled = 46;
        } else {
            scaled = Math.round(6 + ((v - min) / (max - min)) * 86);
        }
        return String.fromCharCode(32 + Math.max(0, Math.min(92, scaled)));
    }).join('');
}

function parseChartInput(val, targetLayout) {
    if (Array.isArray(val)) return val;
    if (targetLayout === 'chart' && typeof val === 'string') {
        const trimmed = val.trim();
        if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
            try {
                const parsed = JSON.parse(trimmed);
                if (Array.isArray(parsed) && parsed.length > 0 && parsed.every((v) => typeof v === 'number' && Number.isFinite(v))) {
                    return parsed;
                }
            } catch {
                // Fall back to regular text if JSON parsing fails
            }
        }
    }
    return null;
}

function truncateUtf8(str, maxBytes) {
    const buf = Buffer.from(String(str), 'utf8');
    if (buf.length <= maxBytes) return String(str);
    let end = maxBytes;
    while (end > 0 && (buf[end] & 0xc0) === 0x80) end--;
    return buf.subarray(0, end).toString('utf8');
}

function prepareCustomImage(spec) {
    let rawData;
    let compressed = true;
    let format = 2;

    if (typeof spec === 'string') {
        rawData = Buffer.from(spec, 'base64');
    } else if (spec && typeof spec === 'object') {
        if (!spec.data) throw new Error('custom_image.data is required');
        rawData = Buffer.from(String(spec.data), 'base64');
        if (spec.compressed !== undefined) compressed = Boolean(spec.compressed);
        if (spec.format !== undefined) format = Number(spec.format);
    } else {
        throw new Error('Invalid custom_image payload');
    }

    let payload = rawData;
    if (!compressed) {
        if (rawData.length !== RAW_IMAGE_BYTES) {
            throw new Error(`Uncompressed custom_image must be ${RAW_IMAGE_BYTES} bytes, got ${rawData.length}`);
        }
        payload = format === 1 ? lzCompress2048(rawData) : lzCompress2048(xorLines32(rawData));
        if (format !== 1) format = 2;
    }

    if (format !== 1 && format !== 2) throw new Error(`Unsupported custom_image format: ${format}`);
    if (payload.length === 0 || payload.length > IMG_MAX_BYTES) {
        throw new Error(`Compressed custom_image size ${payload.length} exceeds ${IMG_MAX_BYTES} bytes`);
    }
    return {payload, format, crc: crc32(payload)};
}

function zbee213PanelExtend() {
    const ALL_KEYS = [
        'line1', 'line2', 'line3', 'line4', 'accent', 'notify_led',
        'invert', 'icon', 'layout', 'rotation', 'custom_image',
    ];

    const fromZigbee = [{
        cluster: CLUSTER_NAME,
        type: ['attributeReport', 'readResponse'],
        convert: (model, msg) => {
            const out = {};
            const d = msg.data;
            for (const k of ['line1', 'line2', 'line3', 'line4']) {
                if (d[k] !== undefined) out[k] = decodeInlineIcon(d[k]);
            }
            if (d.accent !== undefined) out.accent = ACCENTS[d.accent] ?? d.accent;
            if (d.notifyLed !== undefined) out.notify_led = LED_COLORS[d.notifyLed] ?? d.notifyLed;
            if (d.invert !== undefined) out.invert = Boolean(d.invert);
            if (d.icon !== undefined) out.icon = ICONS[d.icon] ?? String(d.icon);
            if (d.layout !== undefined) out.layout = LAYOUTS[d.layout] ?? d.layout;
            if (d.rotation !== undefined) out.rotation = ROTATIONS[d.rotation] ?? String(d.rotation);
            if (d.panelStatus !== undefined) out.panel_status = PANEL_STATUSES[d.panelStatus] ?? d.panelStatus;
            if (d.panelTimeouts !== undefined) out.panel_timeouts = d.panelTimeouts;
            if (d.refreshSeq !== undefined) out.refresh_seq = d.refreshSeq;
            if (d.panelTempRaw !== undefined) {
                const signed = (d.panelTempRaw << 16) >> 16;
                out.panel_temp_raw = d.panelTempRaw;
                out.panel_temp = Math.round((signed / 256) * 10) / 10;
            }
            return out;
        },
    }];

    const toZigbee = [{
        key: ALL_KEYS,
        convertSet: async (entity, key, value, meta) => {
            const msg = meta.message;
            const presentKeys = ALL_KEYS.filter((k) => msg[k] !== undefined);
            if (presentKeys[0] !== key) return;

            const state = {};
            const writes = {};
            const targetLayout = msg.layout ?? meta.state?.layout;

            /* 1. Validate and prepare ALL fields before touching the device */
            const imgSpec = msg.custom_image !== undefined ? prepareCustomImage(msg.custom_image) : null;

            for (const k of ['line1', 'line2', 'line3', 'line4']) {
                if (msg[k] === undefined) continue;
                const chartArr = (k === 'line4') ? parseChartInput(msg[k], targetLayout) : null;
                let s = chartArr ? encodeChartArray(chartArr) : encodeInlineIcon(msg[k]);
                s = truncateUtf8(s, 120);
                writes[k] = s;
                state[k] = decodeInlineIcon(s);
            }

            if (msg.accent !== undefined) {
                const idx = ACCENTS.indexOf(String(msg.accent).toLowerCase());
                if (idx < 0) throw new Error(`Invalid accent: ${msg.accent}`);
                writes.accent = idx;
                state.accent = ACCENTS[idx];
            }
            if (msg.notify_led !== undefined) {
                const idx = LED_COLORS.indexOf(String(msg.notify_led).toLowerCase());
                if (idx < 0) throw new Error(`Invalid notify_led: ${msg.notify_led}`);
                writes.notifyLed = idx;
                state.notify_led = LED_COLORS[idx];
            }
            if (msg.invert !== undefined) {
                writes.invert = msg.invert ? 1 : 0;
                state.invert = Boolean(msg.invert);
            }
            if (msg.icon !== undefined) {
                const id = resolveIconId(msg.icon);
                if (!Number.isInteger(id) || id < 0 || id >= ICONS.length) {
                    throw new Error(`Invalid icon: ${msg.icon}`);
                }
                writes.icon = id;
                state.icon = ICONS[id];
            }
            if (msg.layout !== undefined) {
                const idx = LAYOUTS.indexOf(String(msg.layout).toLowerCase());
                if (idx < 0) throw new Error(`Invalid layout: ${msg.layout}`);
                writes.layout = idx;
                state.layout = LAYOUTS[idx];
            }
            if (msg.rotation !== undefined) {
                const idx = ROTATIONS.indexOf(String(msg.rotation));
                if (idx < 0) throw new Error(`Invalid rotation: ${msg.rotation}`);
                writes.rotation = idx;
                state.rotation = ROTATIONS[idx];
            }

            /* 2. Upload custom image with automatic imgAbort on failure */
            if (imgSpec) {
                const {payload, format, crc} = imgSpec;
                try {
                    await entity.command(CLUSTER_NAME, 'imgBegin', {
                        totalLen: payload.length,
                        crc32: crc,
                        format,
                    }, {disableDefaultResponse: false});

                    for (let off = 0; off < payload.length; off += IMG_CHUNK_BYTES) {
                        const chunk = Array.from(payload.subarray(off, off + IMG_CHUNK_BYTES));
                        await entity.command(CLUSTER_NAME, 'imgData', {
                            offset: off,
                            chunk,
                        }, {disableDefaultResponse: false});
                    }

                    await entity.command(CLUSTER_NAME, 'imgEnd', {}, {disableDefaultResponse: false});
                } catch (err) {
                    await entity.command(CLUSTER_NAME, 'imgAbort', {}, {disableDefaultResponse: true}).catch(() => {});
                    throw err;
                }

                if (msg.layout === undefined) {
                    writes.layout = LAYOUTS.indexOf('custom');
                    state.layout = 'custom';
                }
            }

            /* 3. Chunk attribute writes safely below Zigbee APS unfragmented MTU (4-byte CHAR_STR overhead) */
            let batch = {};
            let batchBytes = 0;
            for (const [attr, attrVal] of Object.entries(writes)) {
                const sz = typeof attrVal === 'string'
                    ? (4 + Buffer.byteLength(attrVal, 'utf8'))
                    : (attr === 'icon' ? 5 : 4);
                if (batchBytes > 0 && batchBytes + sz > 58) {
                    await entity.write(CLUSTER_NAME, batch);
                    batch = {};
                    batchBytes = 0;
                }
                batch[attr] = attrVal;
                batchBytes += sz;
            }
            if (Object.keys(batch).length > 0) {
                await entity.write(CLUSTER_NAME, batch);
            }

            return {state};
        },
        convertGet: async (entity, key) => {
            const map = {
                line1: 'line1', line2: 'line2', line3: 'line3', line4: 'line4',
                accent: 'accent', notify_led: 'notifyLed', invert: 'invert',
                icon: 'icon', layout: 'layout', rotation: 'rotation',
            };
            if (map[key]) await entity.read(CLUSTER_NAME, [map[key]]);
        },
    }];

    const exposesList = [
        e.enum('layout', ea.ALL, LAYOUTS).withDescription('Display layout'),
        e.enum('rotation', ea.ALL, ROTATIONS).withDescription('Display rotation (degrees)'),
        e.enum('icon', ea.ALL, ICONS).withDescription('Built-in 32x32 icon'),
        e.text('line1', ea.ALL).withDescription('Line 1 (or QR payload)'),
        e.text('line2', ea.ALL).withDescription('Line 2'),
        e.text('line3', ea.ALL).withDescription('Line 3'),
        e.text('line4', ea.ALL).withDescription('Line 4 (or JSON array of chart values)'),
        e.enum('accent', ea.ALL, ACCENTS).withDescription('Accent color (yellow falls back to red on BWR)'),
        e.binary('invert', ea.ALL, true, false).withDescription('Dark theme'),
        e.enum('notify_led', ea.ALL, LED_COLORS).withDescription('Blink RGB LED for 5 s'),
        e.enum('panel_status', ea.STATE, PANEL_STATUSES).withDescription('Last EPD refresh status'),
        e.numeric('panel_temp', ea.STATE).withUnit('°C').withDescription('Panel controller temperature'),
        e.numeric('panel_temp_raw', ea.STATE).withDescription('Raw panel temperature register'),
        e.numeric('panel_timeouts', ea.STATE).withDescription('BUSY timeout counter'),
        e.numeric('refresh_seq', ea.STATE).withDescription('Completed refresh counter'),
    ];

    const configure = [
        async (device, coordinatorEndpoint) => {
            const ep = device.getEndpoint(1);
            await reporting.bind(ep, coordinatorEndpoint, ['genPollCtrl', CLUSTER_NAME]);
            await ep.configureReporting(CLUSTER_NAME, [
                {attribute: 'panelStatus', minimumReportInterval: 0, maximumReportInterval: 3600, reportableChange: 1},
                {attribute: 'refreshSeq', minimumReportInterval: 0, maximumReportInterval: 3600, reportableChange: 1},
                {attribute: 'panelTimeouts', minimumReportInterval: 10, maximumReportInterval: 3600, reportableChange: 1},
                {attribute: 'panelTempRaw', minimumReportInterval: 60, maximumReportInterval: 3600, reportableChange: 256},
            ]);
        },
    ];

    return {fromZigbee, toZigbee, exposes: exposesList, configure, isModernExtend: true};
}

export default {
    zigbeeModel: ['ZBee213'],
    model: 'ZBee213',
    vendor: 'steanlab',
    description: 'Hanshow Stellar Pro-213R-N / M3N 2.13" (250x122 BWR) Zigbee e-paper tag',
    ota: true,
    extend: [
        m.deviceAddCustomCluster(CLUSTER_NAME, {
            name: CLUSTER_NAME,
            ID: CLUSTER_ID,
            attributes: {
                line1: {name: 'line1', ID: 0x0000, type: Zcl.DataType.CHAR_STR, write: true},
                line2: {name: 'line2', ID: 0x0001, type: Zcl.DataType.CHAR_STR, write: true},
                line3: {name: 'line3', ID: 0x0002, type: Zcl.DataType.CHAR_STR, write: true},
                line4: {name: 'line4', ID: 0x0003, type: Zcl.DataType.CHAR_STR, write: true},
                accent: {name: 'accent', ID: 0x0004, type: Zcl.DataType.UINT8, write: true, max: 0xff},
                panelTimeouts: {name: 'panelTimeouts', ID: 0x0005, type: Zcl.DataType.UINT8, max: 0xff},
                notifyLed: {name: 'notifyLed', ID: 0x0006, type: Zcl.DataType.UINT8, write: true, max: 0xff},
                panelTempRaw: {name: 'panelTempRaw', ID: 0x0007, type: Zcl.DataType.UINT16, max: 0xffff},
                invert: {name: 'invert', ID: 0x0008, type: Zcl.DataType.BOOLEAN, write: true},
                icon: {name: 'icon', ID: 0x0009, type: Zcl.DataType.UINT16, write: true, max: 0xffff},
                layout: {name: 'layout', ID: 0x000a, type: Zcl.DataType.UINT8, write: true, max: 0xff},
                refreshSeq: {name: 'refreshSeq', ID: 0x000b, type: Zcl.DataType.UINT16, max: 0xffff},
                panelStatus: {name: 'panelStatus', ID: 0x000c, type: Zcl.DataType.UINT8, max: 0xff},
                rotation: {name: 'rotation', ID: 0x000d, type: Zcl.DataType.UINT8, write: true, max: 0xff},
            },
            commands: {
                imgBegin: {
                    name: 'imgBegin',
                    ID: 0x10,
                    parameters: [
                        {name: 'totalLen', type: Zcl.DataType.UINT32, max: 0xffffffff},
                        {name: 'crc32', type: Zcl.DataType.UINT32, max: 0xffffffff},
                        {name: 'format', type: Zcl.DataType.UINT8, max: 0xff},
                    ],
                },
                imgData: {
                    name: 'imgData',
                    ID: 0x11,
                    parameters: [
                        {name: 'offset', type: Zcl.DataType.UINT32, max: 0xffffffff},
                        {name: 'chunk', type: Zcl.BuffaloZclDataType.LIST_UINT8},
                    ],
                },
                imgEnd: {name: 'imgEnd', ID: 0x12, parameters: []},
                imgAbort: {name: 'imgAbort', ID: 0x13, parameters: []},
            },
            commandsResponse: {},
        }),
        m.battery({voltage: true, percentage: true, voltageReporting: true, percentageReporting: true}),
        m.identify(),
        m.commandsOnOff({commands: ['toggle'], bind: true}),
        zbee213PanelExtend(),
    ],
};