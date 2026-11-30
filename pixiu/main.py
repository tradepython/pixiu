import argparse
from multiprocessing import (Pool, Process, Manager, Queue, Value)
from pixiu.api import utc_from_timestamp
from pixiu.chart.live_server import PixiuChartLiveServer
from pixiu.chart.backtest_report import plan_report, write_backtest_report, write_comparison
from pixiu.chart.report_capture import ReportCapture
from pixiu.pxtester import PXTester
from pixiu.builder import EABuilder
from pixiu.optimizer import EAOptimizer
from tabulate import tabulate
from ctypes import c_wchar_p
import json
import uuid
import hashlib
import traceback
import os
import webbrowser
from datetime import datetime
from urllib.parse import urlparse

graph_server = None


class MainApp:
    def __init__(self, args):
        if args.action_name == 'test':
            self.test_names = []
            self.data_file = args.datafile
            self.set_tag(args.tag)

    @staticmethod
    def str2bool(v):
        if isinstance(v, bool):
           return v
        if v.lower() in ('yes', 'true', 't', 'y', '1'):
            return True
        elif v.lower() in ('no', 'false', 'f', 'n', '0'):
            return False
        else:
            raise argparse.ArgumentTypeError('Boolean value expected.')

    @staticmethod
    def parse_graph_url(value):
        if value is None or value is False:
            return None
        if value is True:
            value = "http://127.0.0.1:8050"
        value = str(value).strip()
        if value.lower() in ('no', 'false', 'f', 'n', '0', ''):
            return None
        if value.lower() in ('yes', 'true', 't', 'y', '1'):
            value = "http://127.0.0.1:8050"

        if "://" not in value:
            value = "http://%s" % value
        parsed = urlparse(value)
        if parsed.scheme != "http" or not parsed.hostname:
            raise argparse.ArgumentTypeError("Graph URL must be an HTTP URL, for example http://127.0.0.1:8051")
        port = parsed.port or 8050
        path = parsed.path or "/"
        if path != "/":
            path = "/"
        normalized_url = "%s://%s:%s%s" % (parsed.scheme, parsed.hostname, port, path)
        return {
            "url": normalized_url,
            "host": parsed.hostname,
            "port": port,
        }

    @staticmethod
    def build_test_runtime_options(args):
        fast = bool(getattr(args, "fast", False))
        explain_mode = getattr(args, "explain", "auto")
        explain_enabled = explain_mode == "on" or (explain_mode == "auto" and not fast)
        runtime_options = {
            "profile": "fast" if fast else "default",
            "explain_enabled": explain_enabled,
            "collect_graph_data": not fast,
            "collect_chart_replay": not fast,
            "graph_sample_ticks": 100 if fast else 1,
        }
        max_tick = getattr(args, "max_tick", None)
        if max_tick is not None:
            runtime_options["tick_max_index"] = max_tick
        return runtime_options

    def load_data(self, ext=''):
        try:
            # with open(f"pxdata/{self.data_file}", "r") as f:
            with open(f"pxdata/{self.data_file}{ext}", "r") as f:
                s = f.read()
                return json.loads(s)
        except:
            traceback.print_exc()
        return None

    def save_data(self, data, ext=''):
        try:
            # with open(f"pxdata/{self.data_file}", "w") as f:
            with open(f"pxdata/{self.data_file}{ext}", "w") as f:
                f.write(json.dumps(data))
            return True
        except:
            traceback.print_exc()
        return False
    #
    # def load_data(self):
    #     try:
    #         with open(f"pxdata/{self.data_file}", "r") as f:
    #             s = f.read()
    #             return json.loads(s)
    #     except:
    #         traceback.print_exc()
    #     return None
    #
    # def save_data(self, data):
    #     try:
    #         with open(f"pxdata/{self.data_file}", "w") as f:
    #             f.write(json.dumps(data))
    #         return True
    #     except:
    #         traceback.print_exc()
    #     return False

    def load_tag_data(self, tag):
        if not tag:
            return None
        d = self.load_data()
        if d is None:
            d = {'version': '0.1.0', 'tags': {}}
        return d['tags'][tag]

    def save_tag_data(self, tag, data):
        if not tag:
            return
        d = self.load_data()
        if d is None:
            d = {'version': '0.1.0', 'tags': {}}
        d['tags'][tag] = data
        self.save_data(d)

    def load_tag_graph_data(self, tag):
        if not tag:
            return None
        d = self.load_data(ext=f".{tag}.gd")
        return d

    def save_tag_graph_data(self, tag, data):
        if not tag:
            return
        self.save_data(data, ext=f".{tag}.gd")

    def set_tag(self, tag):
        if tag is None:
            self.tag = hashlib.md5(str(uuid.uuid4()).encode("utf-8")).hexdigest()
        else:
            self.tag = tag

    def output_report(self, reports, compare_reports=[]):
        report_str = f"\n-- Result (Tag: {self.tag}) --\n"
        idx = 1
        data = []
        headers = self.test_names

        for key in reports:
            item = reports[key][self.test_names[0]]
            precision = item.get('precision', 2)
            item_type = item.get('type', 'value')
            # item_aggr = item.get('aggr', None)
            report_str += f"{idx:02d}). {item['desc']}: "
            if len(compare_reports) > 0:
                row = [idx, f"{item['desc']}({self.tag[:12]})"]
            else:
                row = [idx, f"{item['desc']}"]
            report_str = self.gen_report_row(headers, item_type, key, precision, report_str, reports, row)
            data.append(row)
            report_str += "\n"
            for cr in compare_reports:
                row = [idx, f"{item['desc']}({cr['tag'][:12]})"]
                report_str = self.gen_report_row(headers, item_type, key, precision, report_str, cr['reports'], row, reports)
                data.append(row)
                report_str += "\n"
            idx += 1
        #
        headers.append("Total/Avg")
        print(f"Output (Tag: {self.tag}):")
        print(tabulate(data, headers=headers, tablefmt="pretty", stralign="left"))

    def gen_report_row(self, headers, item_type, key, precision, report_str, reports, row, compare_reports=None):
        total_value = 0
        for tn in self.test_names:
            item = reports[key][tn]
            compare_item = None
            if compare_reports:
                compare_item = compare_reports[key][tn]
            v = None
            if item['value'] is not None:
                if item_type == 'value':
                    v = round(item['value'], precision)
                    total_value += v
                    #
                    if compare_item and compare_item['value']:
                        cv = round(compare_item['value'], precision)
                        diff = round(v - cv, precision)
                        if cv < v:
                            v = f"{v} ({diff}) ↑"
                        elif cv > v:
                            v = f"{v} ({diff}) ↓"
                elif item_type == '%':  # %
                    v = round(item['value'] * 100, precision)
                    total_value += v
                    vs = f"{v} %"
                    if compare_item:
                        cv = round(compare_item['value'] * 100, precision)
                        diff = round(v - cv, precision)
                        if cv < v:
                            vs = f"{vs} ({diff}) ↑"
                        elif cv > v:
                            vs = f"{vs} ({diff}) ↓"
                    v = vs
            if v is None:
                v = 0 if item['value'] is None else item['value']
                total_value = v
            report_str += f"{v}  | "
            row.append(v)
        # total
        if total_value is not None:
            if item_type == 'value':
                total_value = f"{round(total_value, precision)} / {round(total_value / len(headers), precision)}"
            if item_type == '%':
                total_value = f"{round(total_value, precision)} % / {round(total_value / len(headers), precision)} %"
        row.append(total_value)
        return report_str


    def run_tester(self, test_config_path, test_name, script_path, log_path, print_log_type, result_value, graph,
                   message_queue, graph_data, exec, runtime_options=None, report_case=None):
        graph_server = None
        try:
            if graph:
                graph_server = PixiuChartLiveServer(message_queue)
            pxt = PXTester(test_config_path=test_config_path, test_name=test_name, script_path=script_path,
                           log_path=log_path, print_log_type=print_log_type, test_result=result_value,
                           tester_graph_server=graph_server, test_graph_data=graph_data,
                           runtime_options=runtime_options)
            if report_case is not None:
                pxt._offline_recorder = ReportCapture()
            if exec:
                # pxt.execute("", sync=True)
                pxt.execute_script("", sync=True)
            else:
                pxt.execute("", sync=True)
        except Exception:
            traceback.print_exc()
            return False if report_case is None else {'name': test_name, 'status': 'failed', 'error': 'Tester failed'}
        if report_case is None:
            return True
        row = {'name': test_name, 'status': 'failed'}
        try:
            report = pxt._offline_recorder.build(pxt, report_case, test_name)
            run = report['run']
            window = run['actual_window']
            row.update(execution_status=run['execution_status'], symbol=run['symbol'], currency=run['currency'],
                       window=' to '.join(str(utc_from_timestamp(window[key])) for key in ('first_time', 'last_time'))
                       if window and None not in window.values() else None,
                       cost_model=run['cost_model'], metrics=report['native_report'], derived=report['derived_report'])
            row['path'] = write_backtest_report(report, report_case['template'], report_case['path'],
                                                replace=report_case.get('replace', True))
            row['status'] = 'written'
        except Exception as exc:
            row['error'] = f'{type(exc).__name__}: {exc}'
        return row

    #
    # def run_tester(self, test_config_path, test_name, script_path, log_path, print_log_type, result_value, graph,
    #                message_queue, graph_data, exec):
    #     graph_server = None
    #     if graph:
    #         graph_server = PixiuChartLiveServer(message_queue)
    #     pxt = PXTester(test_config_path=test_config_path, test_name=test_name, script_path=script_path,
    #                    log_path=log_path, print_log_type=print_log_type, test_result=result_value,
    #                    tester_graph_server=graph_server, test_graph_data=graph_data)
    #     pxt.execute("", sync=True)
    #
    def get_script_path(self, args):
        if not args.scriptpath:
            return None
        if not os.path.isdir(args.scriptpath):
            return args.scriptpath
        if not args.tag:
            return None
        #
        dir_name = os.path.basename(args.scriptpath)
        for flag in ("_V", "_v", "@"):
            script_name = f"{dir_name}{flag}{args.tag}.py"
            script_path = os.path.join(args.scriptpath, script_name)
            if not os.path.isfile(script_path):
                script_path = None
            else:
                break

        return script_path



    def start_mp(self, args, manager, message_queue):
        return self._start_tests(args, manager, message_queue, parallel=True)

    def get_compare_reports(self, args, compare_reports):
        if args.compare:
            for c in args.compare:
                compare_data = self.load_tag_data(c)
                if compare_data:
                    r = {}
                    self.__convert_report(r, compare_data['result'])
                    compare_reports.append(dict(tag=c, reports=r))

    def __convert_report(self, reports, ri):
        for key in ri[self.test_names[0]]['report']:
            reports[key] = {}
            for tn in self.test_names:
                reports[key][tn] = ri[tn]['report'][key]

    def start_sp(self, args, manager, message_queue):
        return self._start_tests(args, manager, message_queue, parallel=False)

    def _start_tests(self, args, manager, message_queue, parallel):
        self.test_names = list(args.testname)
        results = {}
        script_path = self.get_script_path(args)
        if not script_path:
            print("ERROR: Invalid Script Path.")
            return 1
        cases, index = getattr(args, 'offline_report', ({}, None))
        jobs = []
        for test_name in args.testname:
            tr = manager.Value(c_wchar_p, '')
            gd = manager.Value(c_wchar_p, '')
            jobs.append((args.testconfig, test_name, script_path, args.logpath, args.printlogtype, tr,
                         args.graph, message_queue, gd, args.exec, args.runtime_options, cases.get(test_name)))
            results[test_name] = dict(result=tr, graph_data=gd)
        if parallel:
            with Pool(processes=min(len(jobs), os.cpu_count() or 1)) as pool:
                running = [pool.apply_async(self.run_tester, job) for job in jobs]
                summaries = [result.get() for result in running]
        else:
            summaries = [self.run_tester(*job) for job in jobs]
        reports = {}
        ri = {}
        graph_data = {}
        for tn, result in results.items():
            if result['result'].value:
                ri[tn] = json.loads(result['result'].value)
            if result['graph_data'].value:
                graph_data[tn] = json.loads(result['graph_data'].value)
        tag_data = dict(result=ri, utc_time=datetime.utcnow().isoformat())
        self.save_tag_data(self.tag, tag_data)
        self.save_tag_graph_data(self.tag, graph_data)
        if cases:
            for row in summaries:
                if row['status'] == 'written':
                    print(f"Chart report: {row['path']}")
                else:
                    print(f"ERROR: Chart report for {row['name']}: {row['error']}")
            if index is not None:
                try:
                    print(f'Chart comparison: {write_comparison(index, summaries)}')
                except (OSError, ValueError) as exc:
                    print(f'ERROR: Chart comparison: {exc}')
        if len(ri) != len(results):
            print('ERROR: One or more tests did not return a native report.')
        self.test_names = [name for name in self.test_names if name in ri]
        if not self.test_names:
            return 1
        self.__convert_report(reports, ri)
        compare_reports = []
        self.get_compare_reports(args, compare_reports)
        self.output_report(reports, compare_reports)

    def compare_result(self, args):
        self.test_names = args.testname
        #
        #
        reports = {}
        tag_data = self.load_tag_data(self.tag)
        self.__convert_report(reports, tag_data['result'])
        #
        compare_reports = []
        self.get_compare_reports(args, compare_reports)
        self.output_report(reports, compare_reports)

    def send_graph_data(self, graph_server, graph_data):
        if graph_server is None or graph_data is None:
            return False
        for tn in graph_data:
            gd = graph_data[tn]['graph_data']
            chart_replay = graph_data[tn].get('chart_replay', {})
            metadata = chart_replay.get('metadata') if isinstance(chart_replay, dict) else None
            print(f"gd={gd['name'], len(gd['ticks'])}")
            for index, tick in enumerate(gd['ticks']):
                data = dict(cmd='update_data', name=gd['name'], symbol=gd['symbol'], group=gd['group'],
                            data=dict(price=tick))
                if index == 0 and isinstance(metadata, dict):
                    data['data']['metadata'] = metadata
                graph_server.send_message(json.dumps(data))
        return True

    def load_graph_data(self, args, graph_server):
        # self.test_names = args.testname
        # print(self.test_names)
        tag_gd = self.load_tag_graph_data(self.tag)
        # for tn in args.testname:
        #     gd =
        # print(f"tag_gd={type(tag_gd)}")
        self.send_graph_data(graph_server, tag_gd)

        #
        if args.compare:
            for c in args.compare:
                tag_gd = self.load_tag_graph_data(c)
                self.send_graph_data(graph_server, tag_gd)

    # def compare_result(self, args):
    #     self.test_names = args.testname
    #     #
    #     #
    #     reports = {}
    #     tag_data = self.load_tag_data(self.tag)
    #     self.__convert_report(reports, tag_data['result'])
    #     #
    #     compare_reports = []
    #     self.get_compare_reports(args, compare_reports)
    #     self.output_report(reports, compare_reports)
    #
    def build_ea(self, build_config_file, ea_output_path):
        ea_builder = EABuilder({})
        with open(build_config_file) as f:
            build_config_string = f.read()
            build_config = json.loads(build_config_string)
            ea_builder.build(build_config, ea_output_path)

    def optimize_ea(self, config_file, ea_output_path, mode='fast'):
        ea_optimizer = EAOptimizer(dict(config_file_path=config_file, output_path=ea_output_path,))
        ea_optimizer.optimize(options=dict(mode=mode))



def main(*args, **kwargs):
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(help='', dest='action_name', required=True)
    parser_test = subparsers.add_parser('test', help='Test EA')
    parser_test.add_argument('-c', '--testconfig', type=str, required=True, help='Test config path')
    # parser.add_argument('-n', '--testname', type=str, required=True, help='Test name')
    parser_test.add_argument('-n', '--testname',  nargs='+', required=True, help='Test name')
    parser_test.add_argument('-s', '--scriptpath', type=str, required=False, help='Script path')
    parser_test.add_argument('-o', '--logpath', type=str, help='Log path')
    parser_test.add_argument('-p', '--printlogtype', nargs='+', default=None, required=False,
                        help='Print log type,  account order ea report')
    parser_test.add_argument('-m', '--multiprocessing', type=MainApp.str2bool, default=True, help='Multiprocessing mode')
    parser_test.add_argument('-t', '--tag', type=str, help='Tag')
    parser_test.add_argument('-l', '--datafile', type=str, default='_pixiu_data.json', help='Data file name')
    parser_test.add_argument('-r', '--compare', nargs='+', help='Compare with the tags list')
    parser_test.add_argument('-g', '--graph', type=str, default=None,
                             help='Display tester live chart at the given URL, for example http://127.0.0.1:8051')
    report_group = parser_test.add_mutually_exclusive_group()
    report_group.add_argument('--chart-report', dest='chartreport', type=str,
                             help='Set the offline HTML output path (default for a normal backtest: pxdata/reports/<run_id>/).'
                                  ' Use a directory for multiple tests. Also enables export in --fast mode.')
    report_group.add_argument('--no-chart-report', action='store_true', help='Disable offline report export.')
    parser_test.add_argument('--report-template', help='Offline HTML template ID (default: review).')
    parser_test.add_argument('--report-template-dir', help='Override the user HTML template directory.')
    parser_test.add_argument('--report-layout', help='Initial display layout JSON file for an offline report.')
    parser_test.add_argument('--fast', action='store_true',
                             help='Use a fast local test profile: report-only logs, sampled/disabled chart data,'
                                  ' and Explain and offline HTML export off by default.')
    parser_test.add_argument('--explain', choices=('auto', 'on', 'off'), default='auto',
                             help='Control EA Explain collection. auto keeps explain on normally and off in --fast mode.')
    parser_test.add_argument('--max-tick', dest='max_tick', type=int, required=False,
                             help='Override tick_max_index for quick smoke tests.')
    parser_test.add_argument('-x', '--exec', type=str, required=False, help='Exec command')
    #
    parser_build = subparsers.add_parser('build', help='Build EA')
    parser_build.add_argument('-c', '--buildconfig', type=str, required=True, help='Build config path')
    parser_build.add_argument('-o', '--output', type=str, required=True, help='EA output path')
    parser_build.add_argument('-t', '--test', type=str, required=False, help='Test')
    #
    parser_build = subparsers.add_parser('optimize', help='Optimize EA')
    parser_build.add_argument('-c', '--optimizeconfig', type=str, required=True, help='Optimize config path')
    parser_build.add_argument('-o', '--output', type=str, required=True, help='EA output path')
    parser_build.add_argument('-t', '--test', type=str, required=False, help='Test')
    parser_build.add_argument('-m', '--mode', type=str, default='fast', required=False, help='Mode')
    # parser_build.add_argument('-b', '--build', type=str, required=False, help='Build EA')

    args = parser.parse_args()
    if args.action_name == 'build':
        MainApp(args).build_ea(args.buildconfig, args.output)
    elif args.action_name == 'optimize':
        MainApp(args).optimize_ea(args.optimizeconfig, args.output, args.mode)
    else:
        full_backtest = bool(args.scriptpath) and not args.exec
        explicit_report = args.chartreport is not None
        if explicit_report and not full_backtest:
            parser_test.error('--chart-report requires a full backtest with --scriptpath')
        if full_backtest and not args.no_chart_report and (explicit_report or not args.fast):
            try:
                args.offline_report = plan_report(args.chartreport, args.testname, args.report_template or 'review',
                                                  args.report_template_dir, args.report_layout)
            except (OSError, ValueError, TypeError, RecursionError) as exc:
                parser_test.error(str(exc))
        elif any(value is not None for value in (args.report_template, args.report_template_dir, args.report_layout)):
            parser_test.error('Template and layout options require an enabled offline report')
        manager = Manager()
        if args.printlogtype is None:
            args.printlogtype = ['report'] if args.fast else ['ea', 'report']
        args.runtime_options = MainApp.build_test_runtime_options(args)
        graph_config = MainApp.parse_graph_url(args.graph)
        args.graph = graph_config["url"] if graph_config else None

        graph_server = None
        message_queue = None

        if graph_config:
            message_queue = manager.Queue()
            graph_server = PixiuChartLiveServer(message_queue, host=graph_config["host"], port=graph_config["port"])
            graph_server.start()
            print("Opening Pixiu live chart: %s" % graph_config["url"])
            webbrowser.open(graph_config["url"])

        if args.scriptpath:
            if args.multiprocessing:
                MainApp(args).start_mp(args, manager, message_queue)
            else:
                MainApp(args).start_sp(args, manager, message_queue)
        elif len(args.compare) > 0 and args.tag:
            MainApp(args).compare_result(args)
            if graph_server is not None:
                MainApp(args).load_graph_data(args, graph_server)
                graph_server.join()
        else:
            print("Error")

        if graph_server:
            graph_server.stop()
    # pxt = PXTester(test_config_path=args.testconfig, test_name=args.testname, script_path=args.scriptpath,
    #                log_path=args.logpath, print_log_type=args.printlogtype)
    # pxt.execute("", sync=True)


if __name__ == '__main__':
    main()
