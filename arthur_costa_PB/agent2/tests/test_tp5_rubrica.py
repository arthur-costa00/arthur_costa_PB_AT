import json
import unittest

from agents.tool_context import ToolContext

from tutor.tools import consultar_rubrica, lookup, rubrica_para_avaliacao


class RubricaTest(unittest.IsolatedAsyncioTestCase):
    async def test_ferramenta_publica_apenas_dados_pedagogicos(self):
        exercicio_id = "py-func-01"
        consulta_interna = lookup(exercicio_id)
        publicacao = rubrica_para_avaliacao(consulta_interna)
        argumentos = json.dumps({"exercicio_id": exercicio_id})
        contexto = ToolContext(context=None, tool_name=consultar_rubrica.name,
                              tool_call_id="rubrica-test", tool_arguments=argumentos)
        resultado = await consultar_rubrica.on_invoke_tool(contexto, argumentos)
        self.assertEqual(json.loads(resultado), publicacao)
        self.assertIn("resposta_integral", consulta_interna["rubrica"])
        self.assertEqual(set(publicacao["rubrica"]), {"id", "enunciado", "gabarito", "criterios"})
        self.assertEqual([c["maximo"] for c in publicacao["rubrica"]["criterios"]], [6, 4])


