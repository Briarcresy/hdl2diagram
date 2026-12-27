"""静态前端应保留源码线索，同时避免把生成器配置当作硬件连接。"""

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from hdl2diagram.hdl.static import build_ir_fallback  # noqa: E402


class StaticFrontends(unittest.TestCase):
    def parse(self, top, **files):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for name, text in files.items():
                path = Path(folder) / name
                path.write_text(text, encoding="utf-8")
                paths.append(path)
            return build_ir_fallback(paths, top)

    def test_generics(self):
        raw = self.parse(
            "Mesh",
            **{
                "Top.scala": """
import chisel3._
class Tile[T] extends Module {}
class Mesh[T <: Data : Arithmetic](val n: Int = f(1, 2))(implicit p: Parameters)
 extends Module {
  val ev = implicitly[Arithmetic[T]]
  val mesh: Seq[Seq[Tile[T]]] = Seq.tabulate(n, n) { (r,c) => Module(new Tile()) }
}
class Gemmini[T <: Data, U <: Data](val config: Config[T,U])(implicit p: Parameters)
 extends LazyRoCC(opcodes = config.opcodes) {}
"""
            },
        )
        self.assertIn("Gemmini", raw["modules"])
        mesh = raw["modules"]["Mesh"]
        self.assertEqual([p["name"] for p in mesh["parameters"]], ["n", "p"])
        (inst,) = mesh["instances"]
        self.assertEqual((inst["instance_name"], inst["count_hint"]), ("mesh", "n×n"))
        self.assertIn("候选实例", raw["parse_warnings"][-1])

    def test_spinal_candidates(self):
        raw = self.parse(
            "Core",
            **{
                "Core.scala": """
import spinal.core._
class Core extends Component {
 def newStage() = { val s = new Stage; s }
 val decode = newStage()
 val wb = ifGen(config.wb)(newStage())
}
class MathPlugin extends Plugin[Core] {}
""",
                "Gen.scala": """
object Gen { def config = CoreConfig(plugins = List(new MathPlugin, new BusPlugin(f(2)))) }
""",
            },
        )
        core = raw["modules"]["Core"]
        self.assertEqual(core["source_hints"]["stage_candidates"], ["decode", "wb"])
        (config,) = core["source_hints"]["config_candidates"]
        self.assertEqual(config["plugins"], ["MathPlugin", "BusPlugin"])
        self.assertEqual(config["loc"], "Gen.scala")
        self.assertFalse(core["instances"])
        self.assertFalse(raw["scopes"]["Core"]["edges"])

    def test_vhdl_nested_end(self):
        raw = self.parse(
            "Top",
            **{
                "top.vhd": """
entity Top is port (a: in bit); end entity;
architecture rtl of Top is
 function f(x: integer) return integer is begin return x; end function;
begin
 g: if true generate begin p: process begin wait; end process; end generate;
 u: entity work.Child generic map (N => f(f(2))) port map (a => a);
end rtl;
entity Other is end;
architecture rtl of Other is begin
 v: component Child port map (a => open);
end architecture;
"""
            },
        )
        (inst,) = raw["modules"]["Top"]["instances"]
        self.assertEqual(inst["instance_name"], "u")
        self.assertEqual(raw["modules"]["Other"]["instances"][0]["instance_name"], "v")

    def test_bsv_nested_types(self):
        raw = self.parse(
            "mkTop",
            **{
                "top.bsv": """
module mkTop#(Bit#(8) data)(Ifc#(Vector#(2, Bit#(8))));
endmodule
"""
            },
        )
        self.assertEqual(raw["modules"]["mkTop"]["parameters"][0]["name"], "data")
