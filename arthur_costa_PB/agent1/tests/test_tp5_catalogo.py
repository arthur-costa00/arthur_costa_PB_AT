import sys
import unittest

from agent.tools import consultar_catalogo


class CatalogoTest(unittest.IsolatedAsyncioTestCase):
    def test_exige_palavra_inteira(self):
        self.assertEqual(consultar_catalogo("IronPython", "iniciante")["recursos"], [])

    def test_normaliza_consulta_sem_mudar_ordenacao(self):
        saida = consultar_catalogo("Introdução a PYTHON!", " INTERMEDIÁRIO ")
        self.assertEqual([r["id"] for r in saida["recursos"]], ["py-04"])

    async def test_schema_e_chamada_mcp(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        server = StdioServerParameters(command=sys.executable, args=["-m", "agent.mcp_server"])
        async with stdio_client(server) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tool, = (await session.list_tools()).tools
                self.assertEqual(tool.name, "buscar_recursos")
                self.assertIn("consulta", tool.inputSchema["properties"])
                self.assertIn("recursos", tool.outputSchema["properties"])
                result = await session.call_tool(
                    tool.name, {"consulta": {"assunto": "Python", "nivel": "iniciante"}}
                )
                self.assertFalse(result.isError)
                self.assertEqual(
                    [r["id"] for r in result.structuredContent["recursos"]],
                    ["py-01", "py-02", "py-03"],
                )
                invalid = await session.call_tool(
                    tool.name, {"consulta": {"assunto": "Python", "nivel": "especialista"}}
                )
                self.assertTrue(invalid.isError)


